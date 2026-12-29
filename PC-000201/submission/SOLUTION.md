## Result

We establish an updated, thermodynamically consistent, post-AME2026 / post-NUBASE2026 probabilistic determination of the neutron drip line $N_{\max}(Z) \equiv \arg\max_N B(Z,N)$ for all elements from sodium to zinc ($Z = 11\text{--}30$), together with existence probabilities $p_{\mathrm{bound}}(Z,N)$, re-entrant odd-$N$/even-$(N+1)$ drip-line jump probabilities, and a Bayesian experimental-design ranking for FRIB and RIKEN RIBF. Our framework combines:

1. **Multi-neutron stability identity:** A ground-state nuclide $(Z,N)$ is particle-bound against prompt $kn$-emission for *all* $k \ge 1$ if and only if its binding energy sets a strict running record along its isotopic chain, $m(Z,N) \equiv B(Z,N) - \max_{N' < N} B(Z,N') > 0$, yielding the algebraic identity $N_{\max}(Z) = \arg\max_N B(Z,N)$. Evaluating only local $(S_{1n} > 0 \land S_{2n} > 0)$ fails in $23.9\%\text{--}39.9\%$ of posterior draws in Ar, Ca, Ni, Cu, and K due to multi-neutron-unstable local pockets.
2. **Thermodynamically Consistent Parity-Structured 2D Gaussian Process (GP) with $A^{-\gamma}$ heteroscedasticity:** Modeling one-neutron separation energy residuals $\delta S_{1n}(Z,N)$ on all four parity sectors simultaneously with a parity-alternating Matérn-3/2 kernel, a first-difference binding-energy nugget $\tau_B^2(2\delta_{NN'}-\delta_{|N-N'|,1})$, tridiagonal experimental covariance $\Sigma_{\mathrm{exp}}$, and universal-kriging 4-parity mean marginalization enforces $S_{2n}(Z,N) \equiv S_{1n}(Z,N) + S_{1n}(Z,N-1)$ and all $S_{kn}$ sums to machine precision ($\max|S_{2n} - [S_{1n}(N)+S_{1n}(N-1)]| = 1.18\times 10^{-14}\text{ MeV}$).
3. **Two-Sided Censored-Existence Bayesian Model Averaging (BMA) via Adaptive Tempered SMC + Vectorized Elliptical Slice Sampling (ESS):** Applied across 10 contiguous all-parity published global nuclear mass tables from 6 theoretical families (`UNEDF2`, `BCPM`, `D1M`, `HFB24`, `HFB26`, `DRHBc` PC-PK1 Oct 2026, `FRDM12`, `WS4`, `KTUY05`, and raw `DZ28`) over their full contiguous published isotopic chains (with no artificial script cutoff). Trained on **AME2026** ($n=508$ neutron-rich $S_{1n}$ data for $Z=8\text{--}38$, $N\ge Z+2$) and jointly conditioned on all **123 unmeasured frontier existence and non-existence observations** from **NUBASE2026** plus confirmed 2024–2026 RIKEN/FRIB discoveries (`110` bound—explicitly including $^{45}\mathrm{Si}$ from Yoshimoto et al., PTEP 2024, and $^{86,87}\mathrm{Zn}$ from Shimizu et al., PRC 2024—plus `13` confirmed unbound beyond $N_0(Z)$). Including confirmed particle-unbound nuclei eliminates the systematic overbinding bias of one-sided BMA (`BCPM` penalized by $\Delta\log Z_{\mathrm{unb}} = -16.56$, `DRHBc` by $-7.83$), yielding posterior weights `UNEDF2 = 0.6935`, `KTUY05 = 0.2052`, `HFB26 = 0.0469`, `HFB24 = 0.0420`, `DZ28 = 0.0111`, `D1M = 0.0012`, and `<0.00005` for `BCPM`, `DRHBc`, `FRDM12`, and `WS4`.

### Complete Post-AME2026 Neutron Drip-Line Bounds ($Z = 8\text{--}30$)

Asterisks (`*`) mark upper credible-interval endpoints that are **truncation-limited** ($\ge 58$) because they coincide with the published endpoint $N_{\mathrm{end}} = 58$ of the dominant `UNEDF2` table; $P_{\mathrm{edge}}(Z) \equiv \sum_m w_m P(N_{\max}^{(m)}(Z) = N_{\mathrm{end}}^{(m)}(Z))$ reports the ensemble-averaged posterior mass sitting at the last $N$ of each model's published chain.

| $Z$ | El | $N_{\max}^{\mathrm{obs}}$ (2026) | Unif GP | 1-Sided BMA | **2-Sided BMA $\mathbb{E}[N_{\max}] \pm \mathrm{SD}$** | **Mode** | **Med** | **68% CI** | **90% CI** | $\Delta(2\text{S}-1\text{S})$ | $P_{\mathrm{odd}}$ | $P_{\mathrm{edge}}$ | Top-3 PMF ($N:p$) |
|---:|:---|---:|---:|---:|---:|---:|---:|:---:|:---:|---:|---:|---:|:---|
| 8 | O | 16 ($^{24}\mathrm{O}$) | 18.1 | 18.4 | **16.11 $\pm$ 0.66** | **16** | **16** | [16, 16] | [16, 16] | $-2.30$ | 0.00 | — | 16:0.97, 18:0.02, 20:0.01 |
| 9 | F | 22 ($^{31}\mathrm{F}$) | 21.4 | 22.2 | **21.98 $\pm$ 0.23** | **22** | **22** | [22, 22] | [22, 22] | $-0.17$ | 0.00 | — | 22:0.99, 20:0.01, 24:0.00 |
| 10 | Ne | 24 ($^{34}\mathrm{Ne}$) | 24.0 | 24.7 | **24.10 $\pm$ 0.78** | **24** | **24** | [24, 24] | [24, 24] | $-0.62$ | 0.00 | — | 24:0.97, 28:0.02, 22:0.01 |
| 11 | Na | 28 ($^{39}\mathrm{Na}$) | 26.3 | 28.5 | **28.82 $\pm$ 1.64** | **28** | **28** | [28, 30] | [28, 32] | $+0.36$ | 0.05 | 0.000 | 28:0.66, 30:0.13, 32:0.10 |
| 12 | Mg | 28 ($^{40}\mathrm{Mg}$) | 28.6 | 30.4 | **31.06 $\pm$ 1.91** | **32** | **32** | [28, 34] | [28, 34] | $+0.66$ | 0.01 | 0.014 | 32:0.35, 30:0.32, 34:0.17 |
| 13 | Al | 30 ($^{43}\mathrm{Al}$) | 31.0 | 32.3 | **32.60 $\pm$ 1.28** | **32** | **32** | [32, 34] | [30, 34] | $+0.32$ | 0.12 | 0.002 | 32:0.41, 34:0.38, 30:0.09 |
| 14 | Si | 32 ($^{46}\mathrm{Si}$) | 32.5 | 33.1 | **33.36 $\pm$ 0.96** | **34** | **34** | [32, 34] | [32, 34] | $+0.25$ | 0.01 | 0.006 | 34:0.66, 32:0.32, 33:0.01 |
| 15 | P | 32 ($^{47}\mathrm{P}$) | 33.9 | 33.9 | **33.94 $\pm$ 0.39** | **34** | **34** | [34, 34] | [33, 34] | $-0.00$ | 0.03 | 0.000 | 34:0.94, 33:0.03, 32:0.02 |
| 16 | S | 33 ($^{49}\mathrm{S}$) | 35.2 | 35.0 | **34.60 $\pm$ 1.03** | **34** | **34** | [34, 36] | [34, 36] | $-0.44$ | 0.00 | 0.006 | 34:0.73, 36:0.25, 38:0.02 |
| 17 | Cl | 35 ($^{52}\mathrm{Cl}$) | 38.0 | 38.3 | **37.73 $\pm$ 1.85** | **36** | **38** | [36, 40] | [36, 41] | $-0.56$ | 0.09 | 0.000 | 36:0.37, 38:0.32, 40:0.19 |
| 18 | Ar | 36 ($^{54}\mathrm{Ar}$) | 41.7 | 41.6 | **40.85 $\pm$ 1.93** | **40** | **40** | [40, 42] | [38, 44] | $-0.73$ | 0.00 | 0.000 | 40:0.66, 42:0.16, 44:0.10 |
| 19 | K | 40 ($^{59}\mathrm{K}$) | 45.4 | 45.5 | **44.79 $\pm$ 3.70** | **40** | **44** | [40, 48] | [40, 52] | $-0.76$ | 0.09 | 0.009 | 40:0.19, 42:0.19, 46:0.17 |
| 20 | Ca | 40 ($^{60}\mathrm{Ca}$) | 49.2 | 50.3 | **51.83 $\pm$ 4.05** | **50** | **50** | [48, 56] | **[44, 58]\*** | $+1.53$ | 0.00 | **0.134** | 50:0.28, 56:0.24, 48:0.12 |
| 21 | Sc | 42 ($^{63}\mathrm{Sc}$) | 51.4 | 52.6 | **54.34 $\pm$ 2.93** | **56** | **56** | **[51, 58]\*** | **[50, 58]\*** | $+1.77$ | 0.06 | **0.211** | 56:0.31, 58:0.21, 52:0.20 |
| 22 | Ti | 44 ($^{66}\mathrm{Ti}$) | 52.7 | 53.7 | **55.46 $\pm$ 2.74** | **58** | **56** | [52, 58] | [50, 58] | $+1.76$ | 0.00 | 0.000 | 58:0.40, 56:0.27, 52:0.22 |
| 23 | V | 45 ($^{68}\mathrm{V}$) | 53.8 | 54.9 | **56.30 $\pm$ 2.38** | **58** | **58** | [54, 58] | [52, 58] | $+1.37$ | 0.03 | 0.000 | 58:0.54, 56:0.14, 54:0.13 |
| 24 | Cr | 48 ($^{72}\mathrm{Cr}$) | 55.4 | 56.0 | **57.05 $\pm$ 1.87** | **58** | **58** | [54, 58] | [54, 60] | $+1.02$ | 0.00 | 0.000 | 58:0.61, 54:0.17, 56:0.12 |
| 25 | Mn | 50 ($^{75}\mathrm{Mn}$) | 56.7 | 57.0 | **57.78 $\pm$ 1.44** | **58** | **58** | [56, 58] | [55, 60] | $+0.74$ | 0.03 | 0.001 | 58:0.63, 56:0.16, 60:0.14 |
| 26 | Fe | 51 ($^{77}\mathrm{Fe}$) | 58.4 | 58.5 | **58.68 $\pm$ 1.16** | **58** | **58** | [58, 60] | [58, 60] | $+0.16$ | 0.00 | 0.000 | 58:0.62, 60:0.34, 56:0.03 |
| 27 | Co | 53 ($^{80}\mathrm{Co}$) | 59.8 | 59.7 | **59.24 $\pm$ 1.31** | **58** | **60** | [58, 60] | [58, 62] | $-0.48$ | 0.02 | 0.001 | 58:0.46, 60:0.44, 62:0.08 |
| 28 | Ni | 54 ($^{82}\mathrm{Ni}$) | 62.0 | 61.8 | **60.25 $\pm$ 1.96** | **60** | **60** | [58, 62] | [58, 64] | $-1.55$ | 0.00 | 0.004 | 60:0.43, 58:0.28, 62:0.21 |
| 29 | Cu | 56 ($^{85}\mathrm{Cu}$) | 66.2 | 66.7 | **66.43 $\pm$ 3.66** | **68** | **68** | [62, 70] | [60, 72] | $-0.24$ | 0.04 | 0.000 | 68:0.28, 70:0.16, 66:0.14 |
| 30 | Zn | 57 ($^{87}\mathrm{Zn}$) | 69.5 | 70.1 | **70.42 $\pm$ 2.30** | **70** | **70** | [68, 72] | [68, 74] | $+0.35$ | 0.03 | 0.000 | 70:0.35, 68:0.23, 72:0.22 |

### Key Physics, Truncation, & Experimental-Design Findings

- **Tightest bounds beyond neon:** $^{49}\mathrm{P}$ ($N_{\max}=34$, $94\%$ probability, 90% CI $[33,34]$); $^{39}\mathrm{Na}$ ($N_{\max}=28$, $66\%$ probability, $p_{\mathrm{bound}}(^{40}\mathrm{Na})=0.093$, $p_{\mathrm{bound}}(^{41}\mathrm{Na})=0.229$); $^{48}\mathrm{Si}$ favored as the Si drip line ($66\%$ at $N=34$ vs $32\%$ at $N=32$, $p_{\mathrm{bound}}(^{48}\mathrm{Si})=0.666$, 90% CI $[32,34]$; with confirmed $^{45}\mathrm{Si}$ and $^{46}\mathrm{Si}$ conditioned in $\mathcal{C}_+$); $^{50}\mathrm{S}$ ($73\%$ at $N=34$, $25\%$ at $N=36$).
- **Calcium & Scandium truncation-limited upper bounds:** For Ca ($Z=20$), $^{70}\mathrm{Ca}$ ($N=50$) is the posterior mode and median ($28\%$, with a secondary peak at $N=56$, $24\%$), with $p_{\mathrm{bound}}(^{61}\mathrm{Ca})=0.270$ ($73\%$ $1n$-unbound; note $^{61}\mathrm{Ca}$ remains unconfirmed after a single candidate event in Tarasov et al., PRC 2025), $p_{\mathrm{bound}}(^{68}\mathrm{Ca})=0.766$, $p_{\mathrm{bound}}(^{70}\mathrm{Ca})=0.646$, and $p_{\mathrm{bound}}(^{72}\mathrm{Ca})=0.380$. Crucially, **$13.4\%$ of the averaged Ca posterior and $21.1\%$ of the averaged Sc posterior sit at the last $N$ of a published model chain** (`UNEDF2` ends at $N=58$ for both Ca [`12.2%` of its draws $\to 8.5\%$ ensemble mass] and Sc [`30.5%` $\to 21.1\%$ ensemble mass]; `HFB24` and `HFB26` end at $N=50$ for Ca [`47.8%` and `61.8%` $\to 2.0\%$ and $2.9\%$ ensemble mass]). Consequently, the 90% upper limit $N_{\max}=58$ for Ca (and both the 68% and 90% upper limits $N_{\max}=58$ for Sc) are **truncation-limited ($\ge 58$)** and their posterior means are lower-bounded by published table cutoffs. Removing the script's previous `raw N_max + 10` cap eliminated artificial truncation everywhere else: all other 18 elements ($Z=11\text{--}19, 22\text{--}30$) have $P_{\mathrm{edge}} \le 0.014$ (including Ar `0.000`, K `0.009`, Ti–Zn $\le 0.004$).
- **Nickel ($Z=28$) benchmark:** The posterior mode and median lie at $N_{\max}(\mathrm{Ni})=60$ ($^{88}\mathrm{Ni}$, $P=43.2\%$, mean $60.25 \pm 1.96$, 68% CI $[58, 62]$), four neutrons below the Neufcourt et al. (2020) point estimate of $^{92}\mathrm{Ni}$ ($N=64$; $\Delta\mathbb{E}[N_{\max}]=-1.55$ relative to one-sided BMA and $-0.75$ from 2020 to 2026 data). **However, the 90% credible interval $[58, 64]$ still encompasses $^{92}\mathrm{Ni}$** ($P(N=64)=7.1\%$, $P(N\ge 64)=8.4\%$), so $^{92}\mathrm{Ni}$ is disfavored rather than excluded.
- **Quantitative impacts of $^{39}\mathrm{Na}$ (Ahn et al., PRL 2022) and $^{45}\mathrm{Si}$ (Yoshimoto et al., PTEP 2024):**
  - Conditioning on $^{39}\mathrm{Na}$ alone cuts `KTUY05` weight from `0.6648` to `0.2052` ($\Delta\log Z = -3.43$), raises `UNEDF2` (`0.2725 -> 0.6935`), and shifts $\mathbb{E}[N_{\max}]$ outward across the $N=28$ island of inversion (Na `+2.40`, Mg `+1.44`, Al `+0.87`, Si `+0.78`) and Ca–Ti (`+1.37` to `+2.37`).
  - Conditioning on the odd-$N$ nucleus $^{45}\mathrm{Si}$ alone penalizes `DZ28` heavily ($\Delta\log Z = -2.70$, cutting its weight from `0.1016` to `0.0111`), lifts `UNEDF2` from `0.5112` to `0.6935` ($\Delta\log Z = -0.19$), reduces `KTUY05` (`0.2801 -> 0.2052`), and shifts Mg (`+0.61`, mode/med `30/30 -> 32/32`), Al (`+0.56`), Si (`+0.29`, mode/med `32/33 -> 34/34`), Ca (`+0.57`), Sc (`+0.93`, mode/med `50/52 -> 56/56`), and Ti (`+1.16`, mode/med `52/54 -> 58/56`).
- **Predicted re-entrant odd-$N$/even-$(N+1)$ drip-line jumps:** Beyond reproducing the three established post-neon jumps ($^{39}\mathrm{Mg}\to^{40}\mathrm{Mg}$: `0.994`, $^{36}\mathrm{Na}\to^{37}\mathrm{Na}$: `0.982`, $^{38}\mathrm{Na}\to^{39}\mathrm{Na}$: `0.946`), our joint all-parity posterior predicts high-probability unobserved re-entrant jumps at $^{57}\mathrm{Ar}\to^{58}\mathrm{Ar}$ (`0.870`), $^{65}\mathrm{Ca}\to^{66}\mathrm{Ca}$ (`0.768`), $^{55}\mathrm{Ar}\to^{56}\mathrm{Ar}$ (`0.741`), $^{73}\mathrm{Ti}\to^{74}\mathrm{Ti}$ (`0.731`), $^{67}\mathrm{Ca}\to^{68}\mathrm{Ca}$ (`0.729`), $^{61}\mathrm{Ca}\to^{62}\mathrm{Ca}$ (`0.724`), $^{63}\mathrm{Ca}\to^{64}\mathrm{Ca}$ (`0.685`), $^{41}\mathrm{Mg}\to^{42}\mathrm{Mg}$ (`0.671`), $^{71}\mathrm{Ti}\to^{72}\mathrm{Ti}$ (`0.627`), and $^{69}\mathrm{Ca}\to^{70}\mathrm{Ca}$ (`0.621`).
- **Optimal FRIB/RIKEN experimental targets (total expected mutual information $I_{\mathrm{tot}}$ on $N_{\max}[11..30]$):**
  - *Unobserved Na–Ca discovery/non-observation targets:* **$^{48}\mathrm{Si}$** (`4.015 bits`, $p=0.66$), **$^{47}\mathrm{Al}$** (`2.993 bits`, $p=0.38$), **$^{44}\mathrm{Mg}$** (`2.845 bits`, $p=0.50$), **$^{60}\mathrm{Ar}$** (`2.747 bits`, $p=0.25$), **$^{76,74,72}\mathrm{Ca}$** (`2.674, 2.538, 2.243 bits`).
  - *Cross-model $N=54\text{--}58$ discriminators (Na–Cr):* **$^{82}\mathrm{Cr}$** (`5.406 bits`), **$^{79}\mathrm{V}$** (`5.378 bits`), **$^{78}\mathrm{Ti}$** (`5.254 bits`), **$^{81}\mathrm{V}$** (`4.834 bits`).
  - *Precision mass measurements of already-observed nuclei:* **$^{65,64,66}\mathrm{Ti}$** (`2.759, 2.758, 2.535 bits`), **$^{65}\mathrm{V}$** (`2.190 bits`), **$^{63}\mathrm{Sc}$** (`2.121 bits`), **$^{66,68}\mathrm{V}$** (`1.974, 1.850 bits`).
- **Honest scope of validation (gains and limitations):**
  - *Where Two-Sided BMA (`M3`) improves:* On the 10-year temporal holdout (`2016 -> 2026`, `n_S1n=20`, `n_S2n=8`, `n_Bin=40`), `M3` outperforms raw models (`M0`), uniform GP (`M1`), and one-sided BMA (`M2`) on continuous separation energies ($S_{1n}$ RMSE `0.372 -> 0.246 -> 0.238 -> 0.217 MeV`, NLPD `+0.172 -> +0.140 -> +0.056`; $S_{2n}$ RMSE `0.649 -> 0.499 -> 0.440 -> 0.409 MeV`, NLPD `+0.593 -> +0.542 -> +0.465`) and Binary NLL (`0.083` vs `0.087`/`0.104`, `39/40 = 97.5%`). It also improves continuous metrics on `2016 -> 2020`, achieves the only `18/18 (100.0%)` binary existence accuracy on `2020 -> 2026` (Brier `0.0121`, NLL `0.046`, correctly predicting $^{45}\mathrm{Si}$ from 2020 data), and eliminates one-sided overbinding of `BCPM`/`DRHBc` on confirmed light unbound nuclei.
  - *Where simpler baselines outperform or match `M3`:* On the smaller `2020 -> 2026` continuous test (`n_S1n=13`, `n_S2n=5` interior nuclei), `M3` is **worse** than simpler baselines on $S_{2n}$ (`M3` RMSE `0.265 MeV`, NLPD `+0.362` vs `M0` RMSE `0.144 MeV`, `M2` RMSE `0.205 MeV`/NLPD `+0.197`, and `M1` NLPD `+0.253`) and slightly behind `M1` on $S_{1n}$ (`0.177 MeV`/`-0.005` vs `0.156 MeV`/`-0.027`). Across **120 Leave-One-Model-Out (LOMO)** deep-extrapolation tests (6 surrogates $\times$ 20 chains), `M3` is **no better than Uniform GP (`M1`) or `M2` in RMSE or Brier** (`M3` RMSE `2.21` neutrons, Brier `0.0978` vs `M1` RMSE `2.04`, Brier `0.0957`, and `M2` RMSE `2.11`, Brier `0.0900`), while yielding `94%` 90%-CI coverage (`113/120`, closer to nominal `90%` than `M1`'s conservative `100%`, though dropping to `80%` when `UNEDF2` is held out). Finally, the $Z=8\text{--}10$ leave-chains-out check (`Avg P(true) = 0.534` vs `0.467` for `M1` and `0.439` for `M2`) is a **non-blind development diagnostic** because $Z=8\text{--}10$ recovery informed our choice of pure two-sided censored weighting over continuous-mass stacking (Derivation §4).

## Claim

improvement of the published record

## Which open part

Experimental determination of the neutron drip line $N_{\max}(Z)$ beyond neon ($Z > 10$) requires demonstrating both the existence of $(Z, N_{\max})$ and the prompt particle instability of heavier odd-$N$ and even-$N$ isotopes at rare-isotope beam facilities (FRIB, RIKEN RIBF, and the planned FRIB400 upgrade); that experimental proof remains open.

We advance the open **theoretical and statistical UQ record** for PC-000201—specifically addressing four documented limitations of published probabilistic drip-line benchmarks (Neufcourt et al., PRL 2019 & PRC 2020; Stroberg et al., PRL 2021; Knight et al., 2026), while carefully bounding what our validation tests establish:

1. **Coherent all-parity & multi-neutron stability:** Previous global BMA analyses modeled $S_{1n}$ and $S_{2n}$ via separate statistical emulators, breaking $S_{2n}(Z,N) \equiv S_{1n}(Z,N) + S_{1n}(Z,N-1)$ and preventing thermodynamically coherent inference on multi-neutron emission ($S_{kn} > 0\;\forall k\ge 1$), $N_{\max}(Z) = \arg\max_N B(Z,N)$, and odd-$N\to$even-$(N+1)$ re-entrant jumps.
2. **Elimination of one-sided BMA overbinding bias:** Previous neutron-side BMA weights (Neufcourt et al., PRC 2020, Table I) conditioned solely on positive bound observations, allowing overbinding functionals to score well and yielding nearly flat weights (`0.04–0.12`). Joint two-sided conditioning on both bound and experimentally confirmed unbound nuclides resolves that selection bias on light unbound nuclei (penalizing `BCPM` by $-16.56$ and `DRHBc` by $-7.83$ in $\log Z$), with the trade-off of sharper weight concentration onto `UNEDF2` (`0.6935`), which does not improve LOMO RMSE over a uniform GP or interior `2020->2026` $S_{2n}$ accuracy.
3. **Local chain conditioning on unmeasured existence/non-existence data:** Propagating all 123 audited unmeasured frontier existence and non-existence observations directly into the joint multi-chain GP posterior (rather than only into scalar global weights) updates local separation energies and $N_{\max}(Z)$ bounds along every isotopic chain.
4. **Post-AME2026 / Post-NUBASE2026 / Post-DRHBc-2026 synthesis and transparent table-boundary / validation audit:** Updating global probabilistic drip-line bounds with AME2026, NUBASE2026, confirmed 2022–2026 RIKEN/FRIB discoveries ($^{39}\mathrm{Na}$, $^{27,28}\mathrm{O}$, $^{45,46}\mathrm{Si}$, $^{63}\mathrm{Sc}$, $^{65,66}\mathrm{Ti}$, $^{68}\mathrm{V}$, $^{71,72}\mathrm{Cr}$, $^{74,75}\mathrm{Mn}$, $^{77}\mathrm{Fe}$, $^{79,80}\mathrm{Co}$, $^{84,85}\mathrm{Cu}$, $^{86,87}\mathrm{Zn}$), and the Oct-2026 all-parity covariant `DRHBc` mass table, with explicit accounting for published table truncation in Ca and Sc and full reporting of both positive and negative out-of-sample checks.

## Derivation

### 1. Multi-Neutron Stability Criterion and Drip-Line Identity

For a fixed proton number $Z$, let $B(Z,N)$ denote the nuclear ground-state binding energy and $S_{1n}(Z,N) = B(Z,N) - B(Z,N-1)$. Any $k$-neutron separation energy is identically a telescoping sum:
$$S_{kn}(Z,N) = B(Z,N) - B(Z,N-k) = \sum_{j=0}^{k-1} S_{1n}(Z,N-j).$$
A nuclide $(Z,N)$ is particle-bound against prompt emission of *any* number $k \ge 1$ of neutrons if and only if
$$m(Z,N) \;\equiv\; \min_{k \ge 1} S_{kn}(Z,N) \;=\; B(Z,N) - \max_{N' < N} B(Z,N') \;>\; 0.$$
Therefore, along any isotopic chain anchored at the heaviest precision-measured bound isotope $N_0(Z)$, defining the cumulative binding-energy increment $\Delta B(Z,N) = \sum_{j=N_0(Z)+1}^{N} S_{1n}(Z,j)$ with $\Delta B(Z,N_0)=0$:
$$m(Z,N) = \Delta B(Z,N) - \max_{N_0(Z) \le N' < N} \Delta B(Z,N'), \qquad N_{\max}(Z) = \arg\max_{N \ge N_0(Z)} \Delta B(Z,N).$$
This identity holds algebraically for every ground-state binding-energy sequence: every $N' > N_{\max}(Z)$ has $\Delta B(Z,N') \le \Delta B(Z,N_{\max})$ and hence $m(Z,N') \le 0$ (particle-unstable to $(N'-N_{\max})$-neutron emission), while $N_{\max}(Z)$ itself is the last strict running record. By contrast, raw tables and stochastic draws can exhibit locally positive $(S_{1n} > 0 \land S_{2n} > 0)$ pockets beyond the true drip line that are $3n$-, $4n$-, or $5n$-unbound (e.g., in raw `HFB24`, $^{33}\mathrm{O}$ has $S_{1n}=+0.15\text{ MeV}$ and $S_{2n}=+0.62\text{ MeV}$ yet lies $4.97\text{ MeV}$ below $^{28}\mathrm{O}$; in our post-AME2026 posterior, such local pockets appear in $23.9\%$ of Ar draws, $29.5\%$ of Ca draws, $32.5\%$ of Ni draws, $35.3\%$ of Cu draws, and $39.9\%$ of K draws).

### 2. Audited Data Construction and Contiguous All-Parity Model Ensemble

We assemble official evaluated experimental data strictly without temporal leakage across three historical epochs:
- **`2016`**: AME2016 + NUBASE2016 (`442` bound, `8` unbound in $Z=8\text{--}30$, `0` holes).
- **`2020`**: AME2020 + NUBASE2020 (`459` bound—including $^{39}\mathrm{Na}$, which entered NUBASE2020 with discovery year `2019` following the single event in Ahn et al., PRL 2019 before its 9-event confirmation in Ahn et al., PRL 2022—and `13` unbound in $Z=8\text{--}30$, `0` holes).
- **`2026`**: AME2026 + NUBASE2026 audited line-by-line against 2023–2026 primary discovery papers and post-2020 precision mass measurements (`476` bound, `14` unbound in $Z=8\text{--}30$, `0` holes; incorporating the post-2020 mass updates compiled in AME2026—e.g., Porter et al. 2022, Silwal et al. 2022, Iimura et al. 2023, Erington et al. 2025, Flayol et al. 2026—and the Thoennessen 2024 nuclide-discovery compilation). Specifically, in `nubase.mas26`, several confirmed discoveries lack an explicit `>ns` lower limit in the `dT` uncertainty column (`45Si`, `63Sc`, `65Ti`, `71Cr`, `86Zn`, `87Zn`). Auditing every entry against primary literature confirms inclusion in $\mathcal{C}_+$ of **$^{45,46}\mathrm{Si}$** (Yoshimoto et al., PTEP 2024: 6 events of $^{45}\mathrm{Si}$, 1 of $^{46}\mathrm{Si}$), **$^{84}\mathrm{Cu}$ and $^{86,87}\mathrm{Zn}$** (Shimizu et al., PRC 2024), **$^{63}\mathrm{Sc}$, $^{65,66}\mathrm{Ti}$, $^{68}\mathrm{V}$** (Tarasov et al., PRC 2025), **$^{72}\mathrm{Cr}$, $^{74,75}\mathrm{Mn}$, $^{77}\mathrm{Fe}$, $^{79,80}\mathrm{Co}$, $^{85}\mathrm{Cu}$** (Shimizu et al., PTEP 2026), and **$^{71}\mathrm{Cr}$** (Watters, Tarasov et al., `arXiv:2611.17718`). Two NUBASE2026 systematic placeholders are kept unobserved: $^{41}\mathrm{Mg}$ (blank $T_{1/2}$) and $^{61}\mathrm{Ca}$ (a single unconfirmed candidate event in Tarasov et al., PRC 2025, explicitly noted as unconfirmed in Watters et al., `arXiv:2611.17718`). Confirmed unbound resonances ($^{25\text{--}28}\mathrm{O}$, $^{28,30,32,33}\mathrm{F}$, $^{33,35,36}\mathrm{Ne}$, $^{36,38}\mathrm{Na}$, $^{39}\mathrm{Mg}$; $14$ nuclides in 2026, of which $13$ lie strictly above $N_0(Z)$ since $^{28}\mathrm{F}$ lies below measured $^{29}\mathrm{F}$) are excluded from the bound mass training set and placed in $\mathcal{C}_-$.

To perform coherent all-parity $S_{1n}$ inference across even and odd neutron numbers, we select **10 contiguous all-parity published global mass tables** spanning 6 distinct nuclear-structure families: Skyrme/microscopic/Gogny/Brussels-Montreal HFB EDFs (`UNEDF2`, `BCPM`, `D1M`, `HFB24`, `HFB26`), covariant continuum relativistic HFB (`DRHBc` PC-PK1, Oct 2026 `arXiv:2610.04886`, using `Ebrot_cal`), macroscopic-microscopic models (`FRDM12`, `WS4`, `KTUY05`), and the microscopic shell-model formula (`DZ28`, raw 28-parameter `B(DZ28)` without RBF post-correction). Standard BMEX Skyrme tables (`UNEDF0`, `UNEDF1`, `SV-min`, `SLy4`, `SkP`, `SkM*`) omit unbound odd-$N$ isotopes even before their drip lines and therefore lack contiguous all-parity chains. Crucially, however, the 10 selected tables are **not** untruncated to arbitrary neutron excess: while each model is evaluated across its **entire contiguous published isotopic chain** from $N_0(Z)+1$ to $N_{\mathrm{contig}}^{(m)}(Z)$ (with no artificial script cap), published EDF/HFB tables terminate shortly after their own raw drip lines (e.g., official BMEX `UNEDF2.csv` ends at $N=58$ for both Ca and Sc, and `HFB24`/`HFB26` end at $N=50$ for Ca; see §6).

### 3. Thermodynamically Consistent Parity-Structured Heteroscedastic 2D GP

For each theoretical model $m \in \{1,\dots,10\}$, we model the one-neutron separation energy residual $y_m(Z,N) \equiv S_{1n}^{\mathrm{exp}}(Z,N) - S_{1n}^{(m)}(Z,N)$ on the neutron-rich training domain $8 \le Z \le 38$, $N \ge Z + 2$ ($n=476, 487, 508$ bound measured pairs in 2016, 2020, 2026; excluding $N=Z, Z+1$ removes the sharp $N=Z$ Wigner-energy cusp that otherwise inflates residual variance in light nuclei).

We place a Universal-Kriging Gaussian process prior on $y_m(Z,N)$:
$$y_m(Z,N) = \mathbf{h}(Z,N)^\top \boldsymbol{\beta}_m + f_m(Z,N), \qquad \boldsymbol{\beta}_m \sim \mathcal{N}(\mathbf{0}, \sigma_\beta^2 I_4), \quad \sigma_\beta = 2.0\text{ MeV},$$
where $\mathbf{h}(Z,N) \in \{0,1\}^4$ indicates the parity sector $(Z\bmod 2, N\bmod 2)$, capturing systematic parity-dependent pairing offsets. The physics-guided covariance kernel $K_m((Z,N),(Z',N'))$ (cf. Rozalén Sarmiento et al., `arXiv:2609.11714`) decomposes physical nuclear-mass error sources:
$$K_m((Z,N),(Z',N')) = \left(\frac{A A'}{50^2}\right)^{-\gamma_m}\!\Big[ \eta_{s}^2 k_{\mathrm{M32}}(r_s) + (-1)^{N+N'}\eta_{p}^2 k_{\mathrm{M32}}(r_p) + \tau_B^2 \delta_{ZZ'}(2\delta_{NN'} - \delta_{|N-N'|,1}) + \sigma_0^2\delta_{ZZ'}\delta_{NN'} \Big],$$
where $A=Z+N$, $k_{\mathrm{M32}}(r)=(1+\sqrt{3}\,r)e^{-\sqrt{3}\,r}$ is the Matérn-3/2 correlation with anisotropic scaled distances $r_\alpha^2 = (Z-Z')^2/\rho_{\alpha Z}^2 + (N-N')^2/\rho_{\alpha N}^2$ ($\alpha\in\{s,p\}$), and:

- **Smooth mean-field term** $\eta_s^2 k_{\mathrm{M32}}(r_s)$ models correlated shell, deformation, and symmetry-energy residuals across $(Z,N)$;
- **Alternating pairing term** $(-1)^{N+N'}\eta_p^2 k_{\mathrm{M32}}(r_p)$ models odd-even staggering errors that cancel naturally in $S_{2n}(Z,N) = S_{1n}(Z,N) + S_{1n}(Z,N-1)$ since $(-1)^{2N-1}=-1$;
- **First-difference binding-energy nugget** $\tau_B^2\delta_{ZZ'}(2\delta_{NN'}-\delta_{|N-N'|,1})$ encodes the covariance of $e_B(Z,N)-e_B(Z,N-1)$ for independent nuclide-level binding-energy noise $e_B \sim \mathcal{N}(0,\tau_B^2)$, whose variance on any $k$-neutron sum $S_{kn}(Z,N)$ telescopes (up to the smooth $A^{-\gamma_m}$ envelope) rather than growing linearly as $k\sigma^2$;
- **Heteroscedastic mass-number scaling** $(A A'/50^2)^{-\gamma_m}$ ($\gamma_m \in [0, 1.2]$) captures the decrease of single-particle level spacing and residual magnitude with increasing mass number $A$ (fitted $\gamma_m \in [0.438, 1.003]$ across all 10 models);
- **Tridiagonal experimental measurement covariance** $\Sigma_{\mathrm{exp}}$ propagates shared mass uncertainties along each isotopic chain: $(\Sigma_{\mathrm{exp}})_{ii} = u_{B}(Z_i,N_i)^2 + u_{B}(Z_i,N_i-1)^2$ and $(\Sigma_{\mathrm{exp}})_{ij} = -u_B(Z_i, N_i-1)^2$ when $(Z_j,N_j)=(Z_i,N_i-1)$.

All 9 hyperparameters $\boldsymbol{\theta}_m$ are optimized by Type-II maximum marginal likelihood (L-BFGS-B with mild quadratic regularization $0.05(\log\rho - \log\rho_0)^2$ on the four correlation lengths) using **analytical gradients** of the negative log marginal likelihood, verified against central finite differences to relative error $2.27\times 10^{-8}$.

Conditioning on all measured neutron-rich $S_{1n}$ data $\mathcal{D}_{\mathrm{mass}}$ yields a closed-form multivariate Gaussian prior predictive distribution $\mathbf{S}_m \mid \mathcal{D}_{\mathrm{mass}} \sim \mathcal{N}(\boldsymbol{\mu}_m, \boldsymbol{\Sigma}_m)$ over the entire unmeasured frontier vector $\mathbf{S}_m = \{S_{1n}(Z,N)\}$ for $Z=8\text{--}30$, $N_0(Z) < N \le N_{\mathrm{contig}}^{(m)}(Z)$. Because $S_{2n}$ and all $S_{kn}$ are linear functionals of $\mathbf{S}_m$, thermodynamic consistency holds identically on every sample.

### 4. Two-Sided Censored Conditioning and Marginal Evidence via Tempered SMC + ESS

Beyond the mass-measured boundary $N_0(Z)$, rare-isotope experiments provide binary existence ($\mathcal{C}_+$, 110 unmeasured bound nuclides in $Z=8\text{--}30$ in 2026) and non-existence ($\mathcal{C}_-$, 13 confirmed unbound nuclides beyond $N_0(Z)$ in 2026) constraints on the nonlinear multi-neutron stability margins $m(Z,N; \mathbf{S}_m)$. We define the two-sided censored likelihood
$$L(\mathbf{S}_m; \mathcal{C}_+, \mathcal{C}_-) = \prod_{(Z,N)\in\mathcal{C}_+} \Phi\!\left(\frac{m(Z,N; \mathbf{S}_m)}{\tau}\right) \prod_{(Z,N)\in\mathcal{C}_-} \Phi\!\left(\frac{-m(Z,N; \mathbf{S}_m)}{\tau}\right),$$
where $\Phi$ is the standard normal CDF (evaluated in log-space via `scipy.special.log_ndtr`) and $\tau = 0.05\text{ MeV}$ ($50\text{ keV}$) represents a soft experimental threshold/width scale (verified stable over $\tau \in \{0.025, 0.050, 0.100\}\text{ MeV}$ and an independent seed to $\max|\Delta\mathbb{E}[N_{\max}]| \le 0.29$ neutrons; note that because $\tau > 0$ is soft, a conditioned observed bound nuclide near threshold such as $^{39}\mathrm{Na}$ or $^{45}\mathrm{Si}$ retains a few percent tail mass with $m \in (-\tau, 0)$, giving conditioned margin positivity `0.950` and `0.978` rather than strictly `1.000`).

Because $m(Z,N; \mathbf{S}_m)$ is piecewise-linear and non-convex via $\max_{N'<N}\Delta B$, we evaluate **both** the joint multi-chain conditioned posterior $p(\mathbf{S}_m \mid \mathcal{D}_{\mathrm{mass}}, \mathcal{C}_+, \mathcal{C}_-, \mathcal{M}_m)$ and the marginal censored evidence
$$Z_m^{(2\mathrm{S})} = P(\mathcal{C}_+, \mathcal{C}_- \mid \mathcal{D}_{\mathrm{mass}}, \mathcal{M}_m) = \mathbb{E}_{\mathbf{S}_m \sim \mathcal{N}(\boldsymbol{\mu}_m,\boldsymbol{\Sigma}_m)}\!\left[ L(\mathbf{S}_m; \mathcal{C}_+, \mathcal{C}_-) \right]$$
via **Adaptive Tempered Sequential Monte Carlo (SMC)** over inverse temperature $0 = \beta_0 < \beta_1 < \dots < \beta_T = 1$ (choosing $\Delta\beta_t$ by bisection to maintain effective sample size $\mathrm{ESS} = 0.70\,P$, with systematic resampling and $3$ vectorized **Elliptical Slice Sampling** sweeps per step in the constrained subspace followed by a single full-dimensional rotation per sweep—algebraically identical to full-dimensional ESS, giving an asymptotically unbiased Monte Carlo estimator whose finite-$P$ seed variance is checked in Section 6). With equal prior model probabilities $P(\mathcal{M}_m) = 1/10$, the Two-Sided Censored BMA weights are
$$w_m^{(2\mathrm{S})} = \frac{Z_m^{(2\mathrm{S})}}{\sum_{m'=1}^{10} Z_{m'}^{(2\mathrm{S})}},$$
and the BMA posterior over $N_{\max}(Z)$ is the hierarchical mixture $P(N_{\max}(Z) = n \mid \mathcal{D}) = \sum_{m=1}^{10} w_m^{(2\mathrm{S})} P(N_{\max}(Z) = n \mid \mathcal{D}, \mathcal{M}_m)$. One-sided BMA (`M2`) is obtained identically by setting $\mathcal{C}_- = \emptyset$.

**Weighting-scheme selection and trade-offs (non-blind $Z=8\text{--}10$ development choice):** During development we also tested prequential frontier-mass weighting and joint continuous+binary Bayesian stacking on out-of-sample frontier $S_{1n}$ masses combined with $\mathcal{C}_+ \cup \mathcal{C}_-$. Both placed $78\%\text{--}99\%$ weight onto global valley-of-stability leaders (such as `WS4`, global RMS `0.305 MeV`, which fails $^{31}\mathrm{F}$ and $^{39}\mathrm{Na}$ with $\log Z_{1\mathrm{s}} = -17.79$) and degraded recovery on the known $Z=8\text{--}10$ drip lines. We therefore adopted pure two-sided censored drip-line evidence $P(\mathcal{C}_+, \mathcal{C}_- \mid \mathcal{D}_{\mathrm{mass}}, \mathcal{M}_m)$ to weight models by drip-line existence/non-existence while letting the GP calibrate each model to $\mathcal{D}_{\mathrm{mass}}$. Because $Z=8\text{--}10$ recovery informed this weighting choice, Section 5's $Z=8\text{--}10$ leave-chains-out check is explicitly a **non-blind development diagnostic**, not an independent blind test. Furthermore, prioritizing drip-line binary evidence concentrates weight onto `UNEDF2` (`0.6935`) and `KTUY05` (`0.2052`) rather than interior-mass leaders—explaining why `M3` does not outperform simpler baselines on the small `2020->2026` interior $S_{2n}$ test (`n=5`) or in LOMO surrogate RMSE.

### 5. Bayesian Experimental Design (Expected Information Gain)

From $K = 10{,}000$ joint posterior draws $\{(\mathcal{M}^{(k)}, \mathbf{S}^{(k)})\}_{k=1}^K$ sampled across models according to $w_m^{(2\mathrm{S})}$, we quantify the value of any candidate experiment on nuclide $(Z',N')$ via the sum of expected Shannon mutual informations (in bits) across all 20 target chains $Z=11\text{--}30$:
$$I_{\mathrm{tot}}(Z',N') = \sum_{Z=11}^{30} I\!\big(N_{\max}(Z)\;;\; Y(Z',N')\big),$$
where $Y(Z',N') = \mathbf{1}[m(Z',N') > 0]$ for an unobserved binary discovery/non-observation experiment, and $Y(Z',N')$ is an 8-quantile discretization of $\Delta B(Z',N')$ for a precision mass measurement of an already-observed unmeasured nucleus. We decompose $I_{\mathrm{tot}} = I_{\mathrm{self}} + I_{\mathrm{cross-}Z}$ and also report $I_{\mathrm{model}} = I(\mathcal{M}; Y(Z',N'))$, showing that top FRIB/RIKEN targets act predominantly as cross-chain and cross-model discriminators ($70\%\text{--}95\%$ of total information comes from narrowing $N_{\max}(Z)$ in neighboring chains via GP correlation and BMA model-weight updating).

### 6. Published Table Boundaries, Removal of Script Cap, and Truncation-Limited Chains

In contrast to our earlier script, we **completely removed** the artificial `raw N_max + 10` cutoff in `build_frontier_grid`, evaluating every model across its full contiguous published table (`n_end == n_contig`, asserted programmatically for all 10 models and all $Z=8\text{--}30$). Removing that script cap eliminated all artificial boundary hits: `DZ28` Ar now continues to $N=56$ (`0.0%` edge hits, down from `24%` when capped at $N=50$) and `UNEDF2` K continues to $N=58$ (`<1%` edge hits, down from `7%` when capped at $N=52$, reducing ensemble $P_{\mathrm{edge}}(\mathrm{K})$ to `0.009` and widening K's 90% CI upper bound to `52`).

However, **genuine truncation of the published EDF/HFB tables remains significant in Ca and Sc**:
- Official BMEX `UNEDF2.csv` (11,305 rows) terminates at **$N_{\mathrm{end}}=58$** for both **Ca** ($^{78}\mathrm{Ca}$, raw $S_{2n}=-0.66\text{ MeV}$) and **Sc** ($^{79}\mathrm{Sc}$, raw $S_{2n}=-0.23\text{ MeV}$), only 2 neutrons past its raw $N_{\max}=56$. No wider published all-parity `UNEDF2` table exists in BMEX/MassExplorer; extending it would require external HFBTHO computations beyond published tables.
- Official `HFB24` and `HFB26` tables terminate at **$N_{\mathrm{end}}=50$** for **Ca** ($^{70}\mathrm{Ca}$).
- Across the full ensemble, the ensemble-averaged boundary hit probability $P_{\mathrm{edge}}(Z) = \sum_m w_m P(N_{\max}^{(m)}(Z) = N_{\mathrm{end}}^{(m)}(Z))$ is **`0.134` (`13.4%`) for Ca** (`0.085` at `UNEDF2` $N=58$ + `0.020` at `HFB24` $N=50$ + `0.029` at `HFB26` $N=50$) and **`0.211` (`21.1%`) for Sc** (entirely at `UNEDF2` $N=58$). Because these probabilities exceed the upper $5\%$ (and for Sc, $16\%$) tail thresholds, the Ca 90% CI upper bound (`58*`) and the Sc 68% and 90% CI upper bounds (`58*`) are **explicitly reported as truncation-limited ($\ge 58$)**. For all other 18 elements ($Z=11\text{--}19, 22\text{--}30$), $P_{\mathrm{edge}}(Z) \le 0.014$ (`Mg: 0.014`, `K: 0.009`, `Si/S: 0.006`, `Ni: 0.004`, `Al: 0.002`, `Mn/Co: 0.001`, and `0.000` for Na, P, Cl, Ar, Ti, V, Cr, Fe, Cu, Zn). For isotope-level $p_{\mathrm{bound}}(Z,N)$ and binary discovery targets beyond a sub-model's table boundary (notably $^{72,74,76}\mathrm{Ca}$ beyond `HFB24`/`HFB26`'s $N_{\mathrm{end}}=50$, combined weight `0.089`), draws beyond $N_{\mathrm{end}}^{(m)}$ are treated as unbound rather than dropping those targets.

## Verification

All data auditing (including $^{45}\mathrm{Si}$, $^{86,87}\mathrm{Zn}$, zero-hole checks, and full contiguous chain checks), analytical gradient checks, production Post-AME2026 Two-Sided vs One-Sided Censored BMA ($P=4000$), algebraic identity & multi-neutron pocket checks, per-model and ensemble table-edge audit, re-entrant jump & deformation diagnostics, FRIB/RIKEN Bayesian Experimental Design, kernel ablation, strict 3-epoch temporal CV (`2016->2020`, `2020->2026`, `2016->2026`), non-blind $Z=8\text{--}10$ leave-chains-out diagnostic, $^{39}\mathrm{Na}$ and $^{45}\mathrm{Si}$ ablations, $\tau$/seed sensitivity checks, and 120-chain Leave-One-Model-Out (LOMO) stress testing are reproduced deterministically by the self-contained script `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero external file reads, zero network calls, embedded `zlib`+`base64` published data payload of 76.3 KB compressed).

Executed standalone (CWD-independent) via `python3 -W error verify.py` on Python 3.12.16 / NumPy 2.2.6 / SciPy 1.15.3, completing in **~85–107 s** with exit code `0` and zero warnings:

```text
================================================================================
PC-000201 VERIFICATION: NEUTRON DRIP LINE BEYOND NEON (Z=11..30)
Post-AME2026 Two-Sided Censored BMA + Exact-Identity Parity-Structured 2D GP
================================================================================

=== 1. EMBEDDED REAL DATA AUDIT, RAW 10-MODEL BENCHMARKS & GP GRADIENT CHECK ===
  Epoch 2016: measured masses (Z=8..38,N>=Z-2)=597 | train S1n(N>=Z+2)=476 | obs_bound(Z=8..30)=442, obs_unb= 8, holes=0
  Epoch 2020: measured masses (Z=8..38,N>=Z-2)=608 | train S1n(N>=Z+2)=487 | obs_bound(Z=8..30)=459, obs_unb=13, holes=0
  Epoch 2026: measured masses (Z=8..38,N>=Z-2)=637 | train S1n(N>=Z+2)=508 | obs_bound(Z=8..30)=476, obs_unb=14, holes=0

  Raw 10-Model Benchmarks (Full-Chart AME2026 RMS, Raw N_max = argmax_N B, & Published Chain End N_contig):
  Model   |  N_tab RMS_BE RMS_S1 RMS_S2 | Raw N_max: O   F  Ne  Na  Mg  Al  Si  Ca  Ni | N_contig(Ar/K/Ca/Sc/Ni)
  ----------------------------------------------------------------------------------------------------------------
  UNEDF2  |  11305  2.035  0.539  0.750 |           18  20  24  26  32  32  34  56  60 | 60/58/58/58/80
  BCPM    |  11073  2.159  0.581  0.797 |           18  20  24  28  28  32  32  48  68 | 51/54/54/57/72
  D1M     |  10554  5.361  0.623  0.877 |           18  20  20  24  26  30  32  46  58 | 48/52/52/54/65
  HFB24   |   8392  0.580  0.485  0.432 |           20  20  24  26  30  32  32  48  64 | 48/49/50/59/66
  HFB26   |   9511  0.598  0.470  0.442 |           20  20  24  26  30  32  34  50  64 | 48/49/50/59/66
  DRHBc   |  10720  1.448  0.696  0.938 |           20  24  28  30  32  36  38  60  70 | 54/58/62/62/72
  FRDM12  |   9318  0.607  0.344  0.450 |           18  22  24  28  28  28  32  48  64 | 65/68/72/74/83
  WS4     |  10237  0.305  0.258  0.270 |           16  20  24  26  28  30  32  44  58 | 52/55/57/59/75
  KTUY05  |   9436  1.102  0.886  0.938 |           18  20  24  26  28  30  32  50  58 | 52/53/57/57/79
  DZ28    |   9210  0.445  0.295  0.340 |           18  20  28  28  28  30  32  50  60 | 56/56/60/60/84

  Analytical GP log-marginal-likelihood gradient vs central FD rel_err = 2.27e-08

=== 2. PRODUCTION POST-AME2026 + POST-NUBASE2026 CENSORED BMA (P=4000, Full Published Chains) ===
  Completed 10-model parallel SMC (P=4000) in 20.3s:
  Model   | #C1  logZ_1s    w_1s | #C2  logZ_2s    w_2s | dLogZ_unb | gamma_A
  ------------------------------------------------------------------------------
  UNEDF2  | 110    -4.92  0.3431 | 123    -6.78  0.6935 |     -1.86 |   0.626
  BCPM    | 110    -5.76  0.1487 | 123   -22.32  0.0000 |    -16.56 |   0.661
  D1M     | 110   -10.15  0.0018 | 123   -13.13  0.0012 |     -2.98 |   0.845
  HFB24   | 110    -5.82  0.1400 | 123    -9.58  0.0420 |     -3.76 |   1.003
  HFB26   | 110    -5.47  0.1978 | 123    -9.47  0.0469 |     -4.00 |   0.953
  DRHBc   | 110   -11.86  0.0003 | 123   -19.69  0.0000 |     -7.83 |   0.438
  FRDM12  | 110   -12.98  0.0001 | 123   -17.49  0.0000 |     -4.52 |   0.763
  WS4     | 110   -17.79  0.0000 | 123   -17.91  0.0000 |     -0.13 |   0.478
  KTUY05  | 110    -6.46  0.0736 | 123    -8.00  0.2052 |     -1.53 |   0.651
  DZ28    | 110    -6.21  0.0945 | 123   -10.91  0.0111 |     -4.70 |   0.453

  Exact thermodynamic identity max|S2n - (S1n(N)+S1n(N-1))| = 1.18e-14 MeV
  Multi-neutron-unstable local (S1n>0 & S2n>0) pocket probability P_pocket(Z) [Z=11..30]:
    Na:0.099, Mg:0.056, Al:0.006, Si:0.005, P:0.001, S:0.025, Cl:0.135, Ar:0.239, K:0.399, Ca:0.295
    Sc:0.119, Ti:0.035, V:0.011, Cr:0.004, Mn:0.017, Fe:0.009, Co:0.019, Ni:0.325, Cu:0.353, Zn:0.112

  Published table-edge boundary audit (full contiguous chains; active models w_2s > 0.01, frac > 0.01):
    UNEDF2  (w=0.6935): Ca(N_end=58):0.122, Sc(N_end=58):0.305
    HFB24   (w=0.0420): Mg(N_end=34):0.085, Si(N_end=36):0.086, S(N_end=38):0.024, Ca(N_end=50):0.478, Co(N_end=65):0.014
    HFB26   (w=0.0469): Mg(N_end=34):0.211, Al(N_end=35):0.038, Si(N_end=36):0.056, S(N_end=38):0.109, K(N_end=49):0.150, Ca(N_end=50):0.618, Mn(N_end=63):0.018, Ni(N_end=66):0.069
    KTUY05  (w=0.2052): NONE >1%
    DZ28    (w=0.0111): NONE >1%
  Ensemble-averaged P_edge(Z) = sum_m w_m P(N_max^(m) == N_end^(m)) [Z=11..30]:
    Na:0.000, Mg:0.014, Al:0.002, Si:0.006, P:0.000, S:0.006, Cl:0.000, Ar:0.000, K:0.009, Ca:0.134
    Sc:0.211, Ti:0.000, V:0.000, Cr:0.000, Mn:0.001, Fe:0.000, Co:0.001, Ni:0.004, Cu:0.000, Zn:0.000
  Truncation-limited breakdown (Ca, Sc):
    Ca (Z=20): total P_edge=0.134 [UNEDF2(N_end=58: 0.122 -> ens 0.085), HFB24(N_end=50: 0.478 -> ens 0.020), HFB26(N_end=50: 0.618 -> ens 0.029)]
    Sc (Z=21): total P_edge=0.211 [UNEDF2(N_end=58: 0.305 -> ens 0.211)]

  FULL POST-AME2026 N_max(Z) POSTERIOR TABLE (Z=8..30; * = truncation-limited upper bound):
   Z El | Nobs |  Unif  1Sid | 2Sid Mean+-SD | Mode  Med |   68% CI |   90% CI | d(2S-1S) | P_odd | P_edg | Top-3 PMF
  ------------------------------------------------------------------------------------------------------------------------------
   8 O  |   16 |  18.1  18.4 |  16.11 +- 0.66 |   16   16 | [16,16]  | [16,16]  |    -2.30 |  0.00 |   -   | 16:0.97, 18:0.02, 20:0.01
   9 F  |   22 |  21.4  22.2 |  21.98 +- 0.23 |   22   22 | [22,22]  | [22,22]  |    -0.17 |  0.00 |   -   | 22:0.99, 20:0.01, 24:0.00
  10 Ne |   24 |  24.0  24.7 |  24.10 +- 0.78 |   24   24 | [24,24]  | [24,24]  |    -0.62 |  0.00 |   -   | 24:0.97, 28:0.02, 22:0.01
  11 Na |   28 |  26.3  28.5 |  28.82 +- 1.64 |   28   28 | [28,30]  | [28,32]  |    +0.36 |  0.05 | 0.000 | 28:0.66, 30:0.13, 32:0.10
  12 Mg |   28 |  28.6  30.4 |  31.06 +- 1.91 |   32   32 | [28,34]  | [28,34]  |    +0.66 |  0.01 | 0.014 | 32:0.35, 30:0.32, 34:0.17
  13 Al |   30 |  31.0  32.3 |  32.60 +- 1.28 |   32   32 | [32,34]  | [30,34]  |    +0.32 |  0.12 | 0.002 | 32:0.41, 34:0.38, 30:0.09
  14 Si |   32 |  32.5  33.1 |  33.36 +- 0.96 |   34   34 | [32,34]  | [32,34]  |    +0.25 |  0.01 | 0.006 | 34:0.66, 32:0.32, 33:0.01
  15 P  |   32 |  33.9  33.9 |  33.94 +- 0.39 |   34   34 | [34,34]  | [33,34]  |    -0.00 |  0.03 | 0.000 | 34:0.94, 33:0.03, 32:0.02
  16 S  |   33 |  35.2  35.0 |  34.60 +- 1.03 |   34   34 | [34,36]  | [34,36]  |    -0.44 |  0.00 | 0.006 | 34:0.73, 36:0.25, 38:0.02
  17 Cl |   35 |  38.0  38.3 |  37.73 +- 1.85 |   36   38 | [36,40]  | [36,41]  |    -0.56 |  0.09 | 0.000 | 36:0.37, 38:0.32, 40:0.19
  18 Ar |   36 |  41.7  41.6 |  40.85 +- 1.93 |   40   40 | [40,42]  | [38,44]  |    -0.73 |  0.00 | 0.000 | 40:0.66, 42:0.16, 44:0.10
  19 K  |   40 |  45.4  45.5 |  44.79 +- 3.70 |   40   44 | [40,48]  | [40,52]  |    -0.76 |  0.09 | 0.009 | 40:0.19, 42:0.19, 46:0.17
  20 Ca |   40 |  49.2  50.3 |  51.83 +- 4.05 |   50   50 | [48,56]  | [44,58]* |    +1.53 |  0.00 | 0.134 | 50:0.28, 56:0.24, 48:0.12
  21 Sc |   42 |  51.4  52.6 |  54.34 +- 2.93 |   56   56 | [51,58]* | [50,58]* |    +1.77 |  0.06 | 0.211 | 56:0.31, 58:0.21, 52:0.20
  22 Ti |   44 |  52.7  53.7 |  55.46 +- 2.74 |   58   56 | [52,58]  | [50,58]  |    +1.76 |  0.00 | 0.000 | 58:0.40, 56:0.27, 52:0.22
  23 V  |   45 |  53.8  54.9 |  56.30 +- 2.38 |   58   58 | [54,58]  | [52,58]  |    +1.37 |  0.03 | 0.000 | 58:0.54, 56:0.14, 54:0.13
  24 Cr |   48 |  55.4  56.0 |  57.05 +- 1.87 |   58   58 | [54,58]  | [54,60]  |    +1.02 |  0.00 | 0.000 | 58:0.61, 54:0.17, 56:0.12
  25 Mn |   50 |  56.7  57.0 |  57.78 +- 1.44 |   58   58 | [56,58]  | [55,60]  |    +0.74 |  0.03 | 0.001 | 58:0.63, 56:0.16, 60:0.14
  26 Fe |   51 |  58.4  58.5 |  58.68 +- 1.16 |   58   58 | [58,60]  | [58,60]  |    +0.16 |  0.00 | 0.000 | 58:0.62, 60:0.34, 56:0.03
  27 Co |   53 |  59.8  59.7 |  59.24 +- 1.31 |   58   60 | [58,60]  | [58,62]  |    -0.48 |  0.02 | 0.001 | 58:0.46, 60:0.44, 62:0.08
  28 Ni |   54 |  62.0  61.8 |  60.25 +- 1.96 |   60   60 | [58,62]  | [58,64]  |    -1.55 |  0.00 | 0.004 | 60:0.43, 58:0.28, 62:0.21
  29 Cu |   56 |  66.2  66.7 |  66.43 +- 3.66 |   68   68 | [62,70]  | [60,72]  |    -0.24 |  0.04 | 0.000 | 68:0.28, 70:0.16, 66:0.14
  30 Zn |   57 |  69.5  70.1 |  70.42 +- 2.30 |   70   70 | [68,72]  | [68,74]  |    +0.35 |  0.03 | 0.000 | 70:0.35, 68:0.23, 72:0.22

  Nickel (Z=28) tail detail: P(N=58)=0.276, P(N=60/88Ni)=0.432, P(N=62)=0.208, P(N=64/92Ni)=0.071, P(N>=64)=0.084 (92Ni inside 90% CI [58,64])

=== 3. KEY FRONTIER p_bound, RE-ENTRANT JUMPS, DEFORMATION & FRIB EXPERIMENTAL DESIGN ===
  Key frontier isotope p_bound(Z,N) (* = conditioned observed bound in b26):
    40Na:0.093, 41Na:0.229, 42Na:0.058, 43Na:0.122, 41Mg:0.111, 42Mg:0.780, 43Mg:0.097, 44Mg:0.499
    44Al:0.700, 45Al:0.853, 46Al:0.237, 47Al:0.378, 45Si*:0.978, 46Si*:1.000, 47Si:0.207, 48Si:0.666
    48P:0.871, 49P:0.946, 50S:1.000, 52S:0.268, 61Ca:0.270, 62Ca:0.994, 64Ca:0.820, 66Ca:0.815
    68Ca:0.766, 70Ca:0.646, 72Ca:0.380, 74Ca:0.345, 76Ca:0.313

  Top odd-N unbound -> even-(N+1) bound re-entrant jumps (Z=11..22, P_reent >= 0.45):
    39Mg(N=27) unb -> 40Mg(N=28) bnd: P_reent=0.994 (p_b(odd)=0.006, p_b(even)=1.000)
    36Na(N=25) unb -> 37Na(N=26) bnd: P_reent=0.982 (p_b(odd)=0.011, p_b(even)=0.993)
    38Na(N=27) unb -> 39Na(N=28) bnd: P_reent=0.946 (p_b(odd)=0.004, p_b(even)=0.950)
    57Ar(N=39) unb -> 58Ar(N=40) bnd: P_reent=0.870 (p_b(odd)=0.074, p_b(even)=0.944)
    65Ca(N=45) unb -> 66Ca(N=46) bnd: P_reent=0.768 (p_b(odd)=0.048, p_b(even)=0.815)
    55Ar(N=37) unb -> 56Ar(N=38) bnd: P_reent=0.741 (p_b(odd)=0.252, p_b(even)=0.993)
    73Ti(N=51) unb -> 74Ti(N=52) bnd: P_reent=0.731 (p_b(odd)=0.187, p_b(even)=0.917)
    67Ca(N=47) unb -> 68Ca(N=48) bnd: P_reent=0.729 (p_b(odd)=0.037, p_b(even)=0.766)
    61Ca(N=41) unb -> 62Ca(N=42) bnd: P_reent=0.724 (p_b(odd)=0.270, p_b(even)=0.994)
    63Ca(N=43) unb -> 64Ca(N=44) bnd: P_reent=0.685 (p_b(odd)=0.136, p_b(even)=0.820)
    41Mg(N=29) unb -> 42Mg(N=30) bnd: P_reent=0.671 (p_b(odd)=0.111, p_b(even)=0.780)
    71Ti(N=49) unb -> 72Ti(N=50) bnd: P_reent=0.627 (p_b(odd)=0.370, p_b(even)=0.997)
    69Ca(N=49) unb -> 70Ca(N=50) bnd: P_reent=0.621 (p_b(odd)=0.026, p_b(even)=0.646)
    70Sc(N=49) unb -> 71Sc(N=50) bnd: P_reent=0.596 (p_b(odd)=0.333, p_b(even)=0.929)
    60K (N=41) unb -> 61K (N=42) bnd: P_reent=0.583 (p_b(odd)=0.150, p_b(even)=0.731)
    75Ti(N=53) unb -> 76Ti(N=54) bnd: P_reent=0.574 (p_b(odd)=0.072, p_b(even)=0.646)

  Published Ground-State Quadrupole Deformations beta_2 along N=28 and N=40 Isotones:
    N=28 (IoI): 39Na(DRHBc=+0.43,FRDM=+0.40,HFB24=+0.44,WS4=+0.30) | 40Mg(DRHBc=+0.44,FRDM=-0.31,HFB24=+0.36,WS4=+0.29) | 41Al(DRHBc=-0.36,FRDM=-0.31,HFB24=-0.33,WS4=-0.23) | 42Si(DRHBc=-0.37,FRDM=-0.31,HFB24=-0.33,WS4=-0.21) | 44S(DRHBc=+0.32,FRDM=-0.25,HFB24=-0.27,WS4=+0.10) | 48Ca(DRHBc=+0.00,FRDM=+0.00,HFB24=+0.12,WS4=-0.01)
    N=40 (IoI): 58Ar(DRHBc=+0.00,FRDM=-0.22,HFB24=+0.09,WS4=-0.19) | 59K(DRHBc=-0.03,FRDM=-0.02,HFB24=-0.08,WS4=-0.03) | 60Ca(DRHBc=+0.00,FRDM=+0.00,HFB24=+0.00,WS4=-0.01) | 62Ti(DRHBc=+0.00,FRDM=+0.00,HFB24=+0.11,WS4=-0.04) | 64Cr(DRHBc=+0.00,FRDM=+0.00,HFB24=+0.19,WS4=+0.23)

  Bayesian Experimental Design (A1): Top 10 Discovery/Non-Observation Targets in Na-Ca (Z=11..20):
    # 1 48Si (Z=14,N=34) | p_bound=0.66 | I_tot=4.015 bits (self=0.913, cross-Z=3.102, model=0.423)
    # 2 47Al (Z=13,N=34) | p_bound=0.38 | I_tot=2.993 bits (self=0.956, cross-Z=2.037, model=0.246)
    # 3 44Mg (Z=12,N=32) | p_bound=0.50 | I_tot=2.845 bits (self=0.903, cross-Z=1.942, model=0.236)
    # 4 60Ar (Z=18,N=42) | p_bound=0.25 | I_tot=2.747 bits (self=0.705, cross-Z=2.042, model=0.283)
    # 5 76Ca (Z=20,N=56) | p_bound=0.32 | I_tot=2.674 bits (self=0.866, cross-Z=1.808, model=0.211)
    # 6 74Ca (Z=20,N=54) | p_bound=0.35 | I_tot=2.538 bits (self=0.687, cross-Z=1.851, model=0.239)
    # 7 72Ca (Z=20,N=52) | p_bound=0.38 | I_tot=2.243 bits (self=0.611, cross-Z=1.632, model=0.214)
    # 8 63K  (Z=19,N=44) | p_bound=0.47 | I_tot=2.146 bits (self=0.599, cross-Z=1.547, model=0.211)
    # 9 45Al (Z=13,N=32) | p_bound=0.86 | I_tot=1.917 bits (self=0.520, cross-Z=1.397, model=0.164)
    #10 44Al (Z=13,N=31) | p_bound=0.70 | I_tot=1.730 bits (self=0.228, cross-Z=1.503, model=0.196)

  Bayesian Experimental Design (A2): Top 8 Discovery/Non-Observation Targets across Na-Cr (Z=11..24):
    # 1 82Cr (Z=24,N=58) | p_bound=0.68 | I_tot=5.406 bits (self=0.903, cross-Z=4.503, model=0.617)
    # 2 79V  (Z=23,N=56) | p_bound=0.71 | I_tot=5.378 bits (self=0.805, cross-Z=4.573, model=0.661)
    # 3 78Ti (Z=22,N=56) | p_bound=0.66 | I_tot=5.254 bits (self=0.854, cross-Z=4.399, model=0.601)
    # 4 81V  (Z=23,N=58) | p_bound=0.56 | I_tot=4.834 bits (self=0.986, cross-Z=3.848, model=0.490)
    # 5 80Cr (Z=24,N=56) | p_bound=0.80 | I_tot=4.268 bits (self=0.703, cross-Z=3.565, model=0.500)
    # 6 77Sc (Z=21,N=56) | p_bound=0.52 | I_tot=4.240 bits (self=0.928, cross-Z=3.312, model=0.428)
    # 7 76Ti (Z=22,N=54) | p_bound=0.65 | I_tot=4.173 bits (self=0.636, cross-Z=3.538, model=0.470)
    # 8 48Si (Z=14,N=34) | p_bound=0.66 | I_tot=4.015 bits (self=0.913, cross-Z=3.102, model=0.423)

  Bayesian Experimental Design (B): Top 10 Observed-but-Unmeasured Precision Mass Targets (Z=11..24):
    # 1 65Ti (Z=22,N=43) | sd(dB)=0.85 MeV | I_tot=2.759 bits (self=0.191, cross-Z=2.567, model=0.352)
    # 2 64Ti (Z=22,N=42) | sd(dB)=0.72 MeV | I_tot=2.758 bits (self=0.186, cross-Z=2.572, model=0.374)
    # 3 66Ti (Z=22,N=44) | sd(dB)=1.02 MeV | I_tot=2.535 bits (self=0.152, cross-Z=2.383, model=0.323)
    # 4 65V  (Z=23,N=42) | sd(dB)=0.45 MeV | I_tot=2.190 bits (self=0.160, cross-Z=2.030, model=0.320)
    # 5 63Sc (Z=21,N=42) | sd(dB)=0.87 MeV | I_tot=2.121 bits (self=0.136, cross-Z=1.985, model=0.265)
    # 6 66V  (Z=23,N=43) | sd(dB)=0.60 MeV | I_tot=1.974 bits (self=0.135, cross-Z=1.839, model=0.307)
    # 7 68V  (Z=23,N=45) | sd(dB)=0.92 MeV | I_tot=1.850 bits (self=0.119, cross-Z=1.732, model=0.283)
    # 8 59K  (Z=19,N=40) | sd(dB)=0.96 MeV | I_tot=1.760 bits (self=0.123, cross-Z=1.638, model=0.168)
    # 9 67V  (Z=23,N=44) | sd(dB)=0.75 MeV | I_tot=1.745 bits (self=0.108, cross-Z=1.637, model=0.276)
    #10 55K  (Z=19,N=36) | sd(dB)=0.36 MeV | I_tot=1.716 bits (self=0.185, cross-Z=1.532, model=0.236)

=== 4. KERNEL ABLATION & STRICT 3-EPOCH TEMPORAL OUT-OF-SAMPLE VALIDATION ===
  Kernel Ablation on 10-yr Temporal Split 2016->2026 (Z=8..38, N>=Z+2, GP Uniform):
    rbf+homo       | S1n(n= 36): RMSE=0.191 NLPD=+0.164 chi2=0.11 c90=1.00 MACE=0.313 || S2n(n= 34): RMSE=0.284 NLPD=+0.340 chi2=0.19 c90=1.00 MACE=0.251
    matern32+homo  | S1n(n= 36): RMSE=0.191 NLPD=+0.165 chi2=0.11 c90=1.00 MACE=0.310 || S2n(n= 34): RMSE=0.277 NLPD=+0.332 chi2=0.19 c90=1.00 MACE=0.265
    matern32+hetA  | S1n(n= 36): RMSE=0.197 NLPD=+0.008 chi2=0.14 c90=1.00 MACE=0.281 || S2n(n= 34): RMSE=0.289 NLPD=+0.187 chi2=0.24 c90=1.00 MACE=0.217
  Completed 2016 & 2020 historical epoch fits (P=2000 each) in 13.0s

--- Temporal Split 2016 -> 2020 | new_S1n=8, new_S2n=4, new_Bin=22 (+17 bound, -5 unb) ---
  M0: Raw Unweighted 10-Model | S1n RMSE=0.631 MeV | S2n RMSE=0.810 MeV
  M1: GP Uniform (prior)      | S1n: RMSE=0.429 NLPD=+0.576 chi2=0.61 c90=0.88 MACE=0.107 | S2n: RMSE=0.533 NLPD=+0.774 chi2=0.47 c90=1.00 MACE=0.092 | Bin: Br=0.0365 NLL=0.124 Acc=21/22 (95.5%)
  M2: 1-Sided BMA (cond)      | S1n: RMSE=0.397 NLPD=+0.518 chi2=0.66 c90=0.88 MACE=0.076 | S2n: RMSE=0.476 NLPD=+0.740 chi2=0.54 c90=1.00 MACE=0.092 | Bin: Br=0.0283 NLL=0.106 Acc=21/22 (95.5%)
  M3: 2-Sided BMA (cond)      | S1n: RMSE=0.365 NLPD=+0.441 chi2=0.63 c90=1.00 MACE=0.086 | S2n: RMSE=0.438 NLPD=+0.676 chi2=0.53 c90=1.00 MACE=0.124 | Bin: Br=0.0354 NLL=0.114 Acc=21/22 (95.5%)

--- Temporal Split 2020 -> 2026 | new_S1n=13, new_S2n=5, new_Bin=18 (+17 bound, -1 unb) ---
  M0: Raw Unweighted 10-Model | S1n RMSE=0.190 MeV | S2n RMSE=0.144 MeV
  M1: GP Uniform (prior)      | S1n: RMSE=0.156 NLPD=-0.027 chi2=0.13 c90=1.00 MACE=0.239 | S2n: RMSE=0.283 NLPD=+0.253 chi2=0.27 c90=1.00 MACE=0.174 | Bin: Br=0.0249 NLL=0.083 Acc=17/18 (94.4%)
  M2: 1-Sided BMA (cond)      | S1n: RMSE=0.179 NLPD=-0.004 chi2=0.32 c90=1.00 MACE=0.153 | S2n: RMSE=0.205 NLPD=+0.197 chi2=0.24 c90=1.00 MACE=0.205 | Bin: Br=0.0205 NLL=0.066 Acc=17/18 (94.4%)
  M3: 2-Sided BMA (cond)      | S1n: RMSE=0.177 NLPD=-0.005 chi2=0.34 c90=1.00 MACE=0.164 | S2n: RMSE=0.265 NLPD=+0.362 chi2=0.40 c90=1.00 MACE=0.116 | Bin: Br=0.0121 NLL=0.046 Acc=18/18 (100.0%)

--- Temporal Split 2016 -> 2026 | new_S1n=20, new_S2n=8, new_Bin=40 (+34 bound, -6 unb) ---
  M0: Raw Unweighted 10-Model | S1n RMSE=0.372 MeV | S2n RMSE=0.649 MeV
  M1: GP Uniform (prior)      | S1n: RMSE=0.246 NLPD=+0.172 chi2=0.20 c90=1.00 MACE=0.234 | S2n: RMSE=0.499 NLPD=+0.593 chi2=0.49 c90=1.00 MACE=0.099 | Bin: Br=0.0304 NLL=0.104 Acc=38/40 (95.0%)
  M2: 1-Sided BMA (cond)      | S1n: RMSE=0.238 NLPD=+0.140 chi2=0.32 c90=1.00 MACE=0.179 | S2n: RMSE=0.440 NLPD=+0.542 chi2=0.59 c90=1.00 MACE=0.089 | Bin: Br=0.0243 NLL=0.087 Acc=39/40 (97.5%)
  M3: 2-Sided BMA (cond)      | S1n: RMSE=0.217 NLPD=+0.056 chi2=0.31 c90=1.00 MACE=0.197 | S2n: RMSE=0.409 NLPD=+0.465 chi2=0.57 c90=1.00 MACE=0.124 | Bin: Br=0.0248 NLL=0.083 Acc=39/40 (97.5%)

  Exact Epoch Shift 2020 -> 2026 (AME2020+NUBASE2020 -> AME2026+NUBASE2026+2024-2026 RIKEN/FRIB):
    Weight shift: UNEDF2:0.354->0.694, HFB24:0.094->0.042, HFB26:0.221->0.047, KTUY05:0.272->0.205, DZ28:0.056->0.011
    E[N_max] Z=11..20: Na:28.57->28.82(+0.25), Mg:30.61->31.06(+0.45), Al:32.15->32.60(+0.46), Si:33.14->33.36(+0.22), P:33.94->33.94(+0.00), S:35.11->34.60(-0.52), Cl:38.56->37.73(-0.84), Ar:42.25->40.85(-1.40), K:46.51->44.79(-1.72), Ca:50.90->51.83(+0.93)
    E[N_max] Z=21..30: Sc:53.02->54.34(+1.32), Ti:54.09->55.46(+1.37), V:55.14->56.30(+1.16), Cr:56.21->57.05(+0.84), Mn:57.31->57.78(+0.47), Fe:58.80->58.68(-0.12), Co:59.52->59.24(-0.28), Ni:61.00->60.25(-0.75), Cu:67.18->66.43(-0.75), Zn:70.29->70.42(+0.13)

=== 5. LIGHT DRIP-LINE LEAVE-CHAINS-OUT CHECK (Z=8, 9, 10 Excluded; Non-Blind Development Diagnostic) ===
  M1: Uniform GP (Z=8..10 held out):
    Z= 8 (O , true=16): mode=16 med=18 mean=18.11 90%CI=[16,21] in90=True P(true)=0.332
    Z= 9 (F , true=22): mode=22 med=22 mean=21.42 90%CI=[20,24] in90=True P(true)=0.516
    Z=10 (Ne, true=24): mode=24 med=24 mean=24.03 90%CI=[22,28] in90=True P(true)=0.553
    Average P(true N_max) across O, F, Ne = 0.467
  M2: 1-Sided BMA (Z=8..10 held out):
    Z= 8 (O , true=16): mode=18 med=18 mean=18.43 90%CI=[16,20] in90=True P(true)=0.182
    Z= 9 (F , true=22): mode=22 med=22 mean=21.48 90%CI=[20,22] in90=True P(true)=0.638
    Z=10 (Ne, true=24): mode=24 med=24 mean=23.78 90%CI=[22,28] in90=True P(true)=0.497
    Average P(true N_max) across O, F, Ne = 0.439
  M3: 2-Sided BMA (Z=8..10 held out):
    Z= 8 (O , true=16): mode=18 med=18 mean=18.22 90%CI=[16,20] in90=True P(true)=0.282
    Z= 9 (F , true=22): mode=22 med=22 mean=21.61 90%CI=[20,22] in90=True P(true)=0.705
    Z=10 (Ne, true=24): mode=24 med=24 mean=23.80 90%CI=[22,26] in90=True P(true)=0.614
    Average P(true N_max) across O, F, Ne = 0.534

=== 6. 39Na & 45Si DISCOVERY ABLATIONS AND SENSITIVITY / CONVERGENCE CHECKS (batched in 24.1s) ===
  Impact of 39Na (Ahn et al. PRL 2022) alone — Weight shift (without -> with 39Na):
    UNEDF2 : 0.2725 -> 0.6935 (dLogZ_39Na = -1.32)
    HFB24  : 0.0334 -> 0.0420 (dLogZ_39Na = -2.03)
    HFB26  : 0.0266 -> 0.0469 (dLogZ_39Na = -1.69)
    KTUY05 : 0.6648 -> 0.2052 (dLogZ_39Na = -3.43)
    DZ28   : 0.0014 -> 0.0111 (dLogZ_39Na = -0.17)
  Impact of 39Na alone — E[N_max(Z)] shift (without -> with 39Na):
    Na:26.42->28.82(+2.40), Mg:29.61->31.06(+1.44), Al:31.73->32.60(+0.87), Si:32.58->33.36(+0.78), P:33.81->33.94(+0.13), S:34.75->34.60(-0.15), Ca:50.46->51.83(+1.37), Sc:52.43->54.34(+1.90), Ti:53.09->55.46(+2.37)

  Impact of 45Si (Yoshimoto et al. PTEP 2024) alone — Weight shift (without -> with 45Si):
    UNEDF2 : 0.5112 -> 0.6935 (dLogZ_45Si = -0.19)
    HFB24  : 0.0590 -> 0.0420 (dLogZ_45Si = -0.83)
    HFB26  : 0.0468 -> 0.0469 (dLogZ_45Si = -0.49)
    KTUY05 : 0.2801 -> 0.2052 (dLogZ_45Si = -0.80)
    DZ28   : 0.1016 -> 0.0111 (dLogZ_45Si = -2.70)
  Impact of 45Si alone — E[N_max(Z)] shift (without -> with 45Si):
    Na:28.56->28.82(+0.26), Mg:30.44->31.06(+0.61), Al:32.04->32.60(+0.56), Si:33.07->33.36(+0.29), P:33.91->33.94(+0.03), S:34.74->34.60(-0.14), Ca:51.26->51.83(+0.57), Sc:53.41->54.34(+0.93), Ti:54.29->55.46(+1.16)

  Likelihood Width tau & Independent Seed Convergence Check (P=2000):
    tau=0.025      | w(UNEDF2)=0.681 w(KTUY)=0.217 w(DZ28)=0.011 w(HFB24+26)=0.089 | Na=28.89 Mg=31.00 Al=32.60 Si=33.35 Ca=51.92 | max|dE|=0.09
    tau=0.050(s2)  | w(UNEDF2)=0.667 w(KTUY)=0.213 w(DZ28)=0.013 w(HFB24+26)=0.106 | Na=28.85 Mg=31.04 Al=32.60 Si=33.33 Ca=51.54 | max|dE|=0.29
    tau=0.100      | w(UNEDF2)=0.658 w(KTUY)=0.243 w(DZ28)=0.011 w(HFB24+26)=0.086 | Na=28.76 Mg=30.96 Al=32.51 Si=33.28 Ca=51.86 | max|dE|=0.17

=== 7. LEAVE-ONE-MODEL-OUT (LOMO) DEEP-EXTRAPOLATION STRESS TEST (6 Surrogates x 20 Chains = 120 Tests, 16.5s) ===
Surrogate |  M1_Unif RMSE/c90 |  M2_1Sid RMSE/c90 |  M3_2Sid RMSE/c90 | M3_Brier
----------------------------------------------------------------------------------
UNEDF2    |   2.98 /  1.00    |   3.20 /  0.80    |   3.09 /  0.80    |   0.1159
HFB24     |   1.19 /  1.00    |   1.38 /  1.00    |   0.97 /  1.00    |   0.0500
HFB26     |   1.10 /  1.00    |   0.87 /  1.00    |   1.05 /  1.00    |   0.0535
FRDM12    |   2.00 /  1.00    |   2.24 /  0.95    |   2.66 /  0.95    |   0.1485
KTUY05    |   1.64 /  1.00    |   1.47 /  1.00    |   2.15 /  1.00    |   0.1106
DZ28      |   2.60 /  1.00    |   2.58 /  0.90    |   2.47 /  0.90    |   0.1182
----------------------------------------------------------------------------------
AGGREGATE |   2.04 /  1.00    |   2.11 /  0.94    |   2.21 /  0.94    |   0.0978 (M1=0.0957, M2=0.0900)

================================================================================
ALL VERIFICATION CHECKS AND ASSERTIONS PASSED (Total elapsed: 85.0s)
================================================================================
```

Notes on validation interpretation:
1. **Temporal continuous vs binary trade-off (`2020 -> 2026` vs `2016 -> 2026`):** On the 5 new `2020 -> 2026` $S_{2n}$ nuclei ($^{50}\mathrm{Ar}$, $^{68}\mathrm{Mn}$, $^{69,70}\mathrm{Fe}$, $^{75}\mathrm{Ni}$—all interior neutron-rich masses well inside the drip line), raw unweighted 10-model averaging (`M0`, RMSE `0.144 MeV`) and one-sided BMA (`M2`, RMSE `0.205 MeV`, NLPD `+0.197`) outperform Two-Sided BMA (`M3`, RMSE `0.265 MeV`, NLPD `+0.362`), and Uniform GP (`M1`) slightly leads on $S_{1n}$ (`0.156 MeV` / `-0.027` vs `0.177 MeV` / `-0.005`). Conversely, `M3` wins on `2020 -> 2026` binary existence (`18/18 = 100.0%`, Brier `0.0121`, NLL `0.046` vs `17/18` for `M1`/`M2`) and outperforms `M0`/`M1`/`M2` on all continuous $S_{1n}$/$S_{2n}$ RMSE and NLPD metrics across the larger 10-year `2016 -> 2026` split (and `2016 -> 2020`). On `2016 -> 2026` binary existence (`34` bound vs `6` unbound, $85\%$ positive class imbalance), `M3` achieves the best Binary NLL (`0.083` vs `0.087`/`0.104`) and ties `M2` on accuracy (`39/40 = 97.5%`), with nearly identical Brier (`0.0248` vs `0.0243`).
2. **LOMO deep-extrapolation trade-off:** In the 120-chain LOMO test, `M3` does **not** beat `M1` (Uniform GP) or `M2` in aggregate RMSE (`2.21` vs `2.04` and `2.11`) or Brier (`0.0978` vs `0.0957` and `0.0900`), because concentrating weight onto a single leading model sharpens uncertainty relative to uniform averaging at the cost of higher error when the true data-generating model is excluded. Its aggregate 90%-CI coverage is `94%` (`113/120`, vs `100%` for `M1`), dropping to `80%` when `UNEDF2` is the held-out surrogate.
3. **Non-blindness of Section 5:** In the $Z=8\text{--}10$ leave-chains-out check, the GP is trained on bound measured masses (including O/F/Ne up to $^{24}\mathrm{O}$, $^{29}\mathrm{F}$, $^{31}\mathrm{Ne}$) while unmeasured constraints for $Z=8,9,10$ ($^{25\text{--}28}\mathrm{O}$, $^{30\text{--}33}\mathrm{F}$, $^{32\text{--}36}\mathrm{Ne}$) are omitted from censored evidence. As noted in Derivation §4, this diagnostic informed rejecting continuous-mass stacking during development and is therefore **not** an independent blind validation.

## Sources

### Problem Statement & Strategic Context
- Nuclear Science Advisory Committee (NSAC), *A New Era of Discovery: The 2023 Long Range Plan for Nuclear Science*, §4.1, pp. 48–50 (2023). https://nuclearsciencefuture.org/wp-content/uploads/2024/03/23-G06476-2024-LRP-8.5x11-pcg-v1.5-3.14.24.pdf
- N. Tsunoda, T. Otsuka, K. Takayanagi, N. Shimizu, T. Suzuki, Y. Utsuno, S. Yoshida, and H. Ueno, *The impact of nuclear shape on the emergence of the neutron dripline*, Nature **587**, 66–71 (2020). https://doi.org/10.1038/s41586-020-2848-x
- D. S. Ahn et al., *Discovery of $^{39}\mathrm{Na}$*, Phys. Rev. Lett. **129**, 212502 (2022). https://doi.org/10.1103/PhysRevLett.129.212502

### Official Evaluated Experimental Mass & Existence Datasets (2016–2026)
- W. J. Huang, G. Audi, M. Wang, F. G. Kondev, S. Naimi, and X. Xu, *The AME2016 atomic mass evaluation (I & II)* and *NUBASE2016*, Chin. Phys. C **41**, 030001–030003 (2017). https://www-nds.iaea.org/amdc/
- F. G. Kondev, M. Wang, W. J. Huang, S. Naimi, and G. Audi, *The NUBASE2020 evaluation* and *AME2020 (I & II)*, Chin. Phys. C **45**, 030001–030003 (2021). https://www-nds.iaea.org/amdc/
- F. G. Kondev, R. Chakma, W. J. Huang, M. Wang, and S. Naimi, *The NUBASE2026 evaluation of fundamental nuclear physics properties*, Chin. Phys. C **50**, 120001 (2026), https://doi.org/10.1088/1674-1137/aebced; W. J. Huang, R. Chakma, M. Wang, F. G. Kondev, and S. Naimi, *The AME2026 atomic mass evaluation (I & II)*, Chin. Phys. C **50**, 120002–120003 (2026). https://www-nds.iaea.org/amdc/ame2026/
- M. Thoennessen, *2023 Update of the Discovery of Nuclides*, Int. J. Mod. Phys. E **33**, 03n04 (2024). https://arxiv.org/abs/2403.17750
- T. Sumikama et al., *Observation of new neutron-rich Mn, Fe, Co, Ni, and Cu isotopes in the vicinity of $^{78}\mathrm{Ni}$*, Phys. Rev. C **95**, 051601(R) (2017). https://doi.org/10.1103/PhysRevC.95.051601
- O. B. Tarasov et al., *Discovery of $^{60}\mathrm{Ca}$ and Implications for the Stability of $^{70}\mathrm{Ca}$*, Phys. Rev. Lett. **121**, 022501 (2018). https://doi.org/10.1103/PhysRevLett.121.022501
- D. S. Ahn et al., *Location of the Neutron Dripline at Fluorine and Neon*, Phys. Rev. Lett. **123**, 212501 (2019). https://doi.org/10.1103/PhysRevLett.123.212501
- Y. Kondo et al., *First observation of $^{28}\mathrm{O}$*, Nature **620**, 965–970 (2023). https://doi.org/10.1038/s41586-023-06352-6
- M. Yoshimoto et al., *Discovery of Neutron-Rich Silicon Isotopes $^{45,46}\mathrm{Si}$*, Prog. Theor. Exp. Phys. **2024**, 101D01 (2024). https://doi.org/10.1093/ptep/ptae155
- Y. Shimizu et al., *Production of new neutron-rich isotopes near the $N=60$ isotones $^{92}\mathrm{Ge}$ and $^{93}\mathrm{As}$ by in-flight fission of a 345 MeV/nucleon $^{238}\mathrm{U}$ beam* ($^{84}\mathrm{Cu}$, $^{86,87}\mathrm{Zn}$), Phys. Rev. C **109**, 044313 (2024). https://doi.org/10.1103/PhysRevC.109.044313
- O. B. Tarasov et al., *Discovery of new isotopes in the fragmentation of $^{82}\mathrm{Se}$ and insights into their production* ($^{63}\mathrm{Sc}$, $^{65,66}\mathrm{Ti}$, $^{68}\mathrm{V}$), Phys. Rev. C **112**, 034604 (2025). https://doi.org/10.1103/573p-7fjp
- Y. Shimizu et al., *Exploration of Neutron-Rich Isotopes around $N=50$ via the In-Flight Fission of a 345 MeV/Nucleon $^{238}\mathrm{U}$ Beam* ($^{72}\mathrm{Cr}$, $^{74,75}\mathrm{Mn}$, $^{77}\mathrm{Fe}$, $^{79,80}\mathrm{Co}$, $^{85}\mathrm{Cu}$), Prog. Theor. Exp. Phys. **2026**, 033D06 (2026). https://doi.org/10.1093/ptep/ptag036
- S. Watters, O. B. Tarasov et al., *Observation of $^{71}\mathrm{Cr}$ and expanded cross-section measurements and analysis of $^{82}\mathrm{Se}$ fragmentation* (Nov 2026). https://arxiv.org/abs/2611.17718
- W. S. Porter et al., *Mapping the $N=40$ Island of Inversion: Precision Mass Measurements of Neutron-rich Fe Isotopes*, Phys. Rev. C **105**, L041301 (2022). https://arxiv.org/abs/2203.10141
- R. Silwal et al., *Summit of the $N=40$ Island of Inversion: precision mass measurements and ab initio calculations of neutron-rich chromium isotopes*, Phys. Lett. B **833**, 137288 (2022). https://arxiv.org/abs/2204.09566
- S. Iimura et al., *A new study of the $N=32$ and $N=34$ shell gap for Ti and V by the first high-precision MRTOF mass measurements at BigRIPS-SLOWRI*, Phys. Rev. Lett. **130**, 012501 (2023). https://arxiv.org/abs/2208.06621
- H. Erington et al., *High-precision Penning trap mass measurements of neutron-rich chlorine isotopes at the $N=28$ shell closure* (2025). https://arxiv.org/abs/2505.18354
- M. Flayol et al., *Island of Inversion in neutron-rich cobalt isotopes revealed from mass measurements* (Sep 2026). https://arxiv.org/abs/2609.10754

### Published Global Theoretical Mass Tables
- **BMEX Database** (`UNEDF2`, `BCPM`, `D1M`, `FRDM12`, `HFB24`): https://github.com/massexplorer/bmex-db — M. Kortelainen et al., Phys. Rev. C **89**, 054314 (2014); M. Baldo et al., Phys. Rev. C **87**, 064305 (2013); S. Goriely et al., Phys. Rev. Lett. **102**, 242501 (2009); S. Goriely, N. Chamel, and J. M. Pearson, Phys. Rev. C **88**, 024308 (2013); P. Möller et al., At. Data Nucl. Data Tables **109–110**, 1 (2016).
- **NSEoS Mass Table Repository** (`HFB26`, `KTUY05`): https://github.com/thomascarreau/NSEoS — S. Goriely et al., Phys. Rev. C **88**, 024308 (2013); H. Koura, T. Tachibana, M. Uno, and M. Yamada, Prog. Theor. Phys. **113**, 305 (2005).
- **Guilin Nuclear Mass Portal** (`WS4`, raw `DZ28`): http://www.imqmd.com/mass/ — N. Wang, M. Liu, X. Wu, and J. Meng, Phys. Lett. B **734**, 215 (2014); J. Duflo and A. P. Zuker, Phys. Rev. C **52**, R23 (1995).
- **DRHBc Mass Table Collaboration** (`PC-PK1` all-parity table), *Nuclear mass table in deformed relativistic Hartree-Bogoliubov theory in continuum, III: nuclei with $8 \le Z \le 120$* (Oct 2026). https://arxiv.org/abs/2610.04886

### Published Theoretical Drip-Line & Statistical UQ Benchmarks
- L. Neufcourt, Y. Cao, W. Nazarewicz, E. Olsen, and F. Viens, *Neutron drip line in the Ca region from Bayesian model averaging*, Phys. Rev. Lett. **122**, 062502 (2019). https://arxiv.org/abs/1901.07632
- L. Neufcourt, Y. Cao, S. A. Giuliani, W. Nazarewicz, E. Olsen, and O. B. Tarasov, *Quantified limits of the nuclear landscape*, Phys. Rev. C **101**, 044307 (2020). https://arxiv.org/abs/2001.05924
- S. R. Stroberg, J. D. Holt, A. Schwenk, and J. Simonis, *Ab initio limits of atomic nuclei*, Phys. Rev. Lett. **126**, 022501 (2021). https://arxiv.org/abs/1905.10475
- Q. Z. Chai, J. C. Pei, N. Fei, and D. W. Guan, *Constraints on the neutron drip-line with the newly observed $^{39}\mathrm{Na}$*, Phys. Rev. C **102**, 014312 (2020). https://arxiv.org/abs/2004.04897
- B. S. Hu et al., *Neutron drip line in calcium isotopes from a chiral interaction* (`N3LO_Texas`, Dec 2025). https://arxiv.org/abs/2512.11723
- B. Knight, S. Lalit, P. Giuliani, K. Godbey, W. Nazarewicz, A. Ravlić, and P.-G. Reinhard, *Beyond Constant Error: Heteroscedastic Bayesian Model Combination for Modeling Unmeasured Nuclei* (Jul 2026). https://arxiv.org/abs/2607.14039
- J. Rozalén Sarmiento et al., *Nuclear-physics-guided Gaussian Processes* (Sep 2026). https://arxiv.org/abs/2609.11714

## Comparison with known results

No other PC-000201 submissions exist on the Physics Commons repository outside the earlier version of this issue (`#11529`). Below we benchmark our revised post-AME2026 Two-Sided Censored BMA + Thermodynamically Consistent GP results directly against the primary published theoretical and statistical drip-line benchmarks:

| Study | Experimental Epoch & Scope | Statistical / Many-Body Formulation | Key Published Predictions | Comparison with Our Post-AME2026 Two-Sided BMA |
|:---|:---|:---|:---|:---|
| **Neufcourt et al.** (PRL 2019 `1901.07632`; PRC 2020 `2001.05924`) | AME2016 + 2017–2018 masses; 11 EDF/FRDM models; one-sided `BMA(n)` on 254 bound nuclei ($20\le Z\le 50$) | Separate GPs on $S_{1n}$ & $S_{2n}$ (breaks $S_{2n}\equiv S_{1n}(N)+S_{1n}(N-1)$); one-sided weights nearly flat (`0.04–0.12`); no local censored GP conditioning | $p_{\mathrm{ex}}(^{68}\mathrm{Ca})\approx 76\%$, $p_{\mathrm{ex}}(^{61}\mathrm{Ca})\approx 46\%$; $2n$ drip line near $^{72}\mathrm{Ca}$, $^{78}\mathrm{Ti}$, $^{92}\mathrm{Ni}$ | **Consistent on Ca/Ti; Ni mode inward but 90% CI overlaps:** $p_{\mathrm{bound}}(^{68}\mathrm{Ca})=76.6\%$, $p_{\mathrm{bound}}(^{61}\mathrm{Ca})=27.0\%$ (stronger $1n$-instability), Ca mode/med $^{70}\mathrm{Ca}$ ($p=64.6\%$, $^{72}\mathrm{Ca}$ $38.0\%$, upper 90% CI $[44,58]^*$ truncation-limited); Ti mode $^{80}\mathrm{Ti}$ ($N=58$) / med $^{78}\mathrm{Ti}$ ($N=56$, 90% CI $[50,58]$); **Ni mode/med lies at $^{88}\mathrm{Ni}$ ($N=60$, $43.2\%$)**, four neutrons below $^{92}\mathrm{Ni}$, while its 90% CI $[58,64]$ still encompasses $^{92}\mathrm{Ni}$ ($P(N=64)=7.1\%$, $P(N\ge 64)=8.4\%$). Two-sided weights concentrate strongly (`0.6935` on `UNEDF2` to `0.0000` on `BCPM`/`DRHBc`). |
| **Stroberg et al.** (PRL 2021 `1905.10475`) | AME2016 + 2018–2019 masses; *ab initio* VS-IMSRG (`1.8/2.0(EM)`, $Z=2\text{--}26$, RMS `3.3 MeV`) | Bayesian linear regression per channel $\alpha\in\{n,p,2n,2p\}$; factored $\mathcal{P}_{\mathrm{bound}}$ (Eq. 3); no censored conditioning on unmeasured existence data | Predicts $\ge 1$ undiscovered bound isotope beyond 2019 limits for Na–Cr; Ca ambiguous from $^{62}\mathrm{Ca}$ with reasonable probability extending past $^{70}\mathrm{Ca}$ | **Consistent & updated with 2020–2026 data:** Our framework favors $^{42}\mathrm{Mg}$ (`78.0%`), $^{45}\mathrm{Al}$ (`85.3%`), $^{48}\mathrm{Si}$ (`66.6%`), and $^{49}\mathrm{P}$ (`94.6%`), places $^{70}\mathrm{Ca}$ at the posterior mode/median (`64.6%` bound, 68% CI $[48,56]$, truncation-limited 90% CI $[44,58]^*$), and directly conditions on 2020–2026 discoveries ($^{39}\mathrm{Na}$, $^{45,46}\mathrm{Si}$, $^{63}\mathrm{Sc}$, $^{65,66}\mathrm{Ti}$, $^{68}\mathrm{V}$, $^{71,72}\mathrm{Cr}$, $^{74,75}\mathrm{Mn}$, $^{77}\mathrm{Fe}$, $^{79,80}\mathrm{Co}$, $^{84,85}\mathrm{Cu}$, $^{86,87}\mathrm{Zn}$). |
| **Chai et al.** (PRC 2020 `2004.04897`) | Constrained by $^{39}\mathrm{Na}$ (1 event in Ahn+2019); coordinate-space Skyrme HFB (`SkM*_ext1`, `UNEDF0_ext1`) | Deterministic 2-functional extrapolation for Na, Mg, Al | $^{39}\mathrm{Na}$ at drip line; $^{42}\mathrm{Mg}$ weakly bound ($S_{2n}=0.29\text{--}0.86\text{ MeV}$); $^{44}\mathrm{Mg}$ marginal ($-0.05$ to $+0.49\text{ MeV}$); $^{45}\mathrm{Al}$ bound ($2.0\text{--}2.4\text{ MeV}$); $^{47}\mathrm{Al}$ marginal ($-0.01$ to $+0.99\text{ MeV}$) | **Close quantitative agreement with UQ:** We find $N_{\max}(\mathrm{Na})=28$ ($^{39}\mathrm{Na}$, $66\%$ probability; $p(^{41}\mathrm{Na})=22.9\%$), $p_{\mathrm{bound}}(^{42}\mathrm{Mg})=78.0\%$, $p_{\mathrm{bound}}(^{44}\mathrm{Mg})=49.9\%$, $p_{\mathrm{bound}}(^{45}\mathrm{Al})=85.3\%$, and $p_{\mathrm{bound}}(^{47}\mathrm{Al})=37.8\%$. |
| **Tsunoda et al.** (Nature 2020) | *Ab initio* MCSM for $Z=9\text{--}12$ (F, Ne, Na, Mg) | Large-scale shell model demonstrating quadrupole-deformation-driven drip-line extension | Strong prolate deformation pushes drip line through $^{39}\mathrm{Na}$ and $^{40,42}\mathrm{Mg}$ before saturating | **Consistent structurally & statistically:** Models capturing strong $N=28$ prolate deformation in $^{39}\mathrm{Na}$ ($\beta_2=+0.40\text{ to }+0.44$ vs $+0.30$ in `WS4`) survive the $^{39}\mathrm{Na}$ ablation, shifting $\mathbb{E}[N_{\max}]$ outward for Na (`+2.40`), Mg (`+1.44`), Al (`+0.87`), and Si (`+0.78`). |
| **Hu et al.** (`arXiv:2512.11723`, Dec 2025) | *Ab initio* CC + VS-IMSRG with chiral `N3LO_Texas` interaction (Ca chain) | Direct chiral-EFT many-body calculation resolving the $N=40$ chiral-EFT vs DFT tension | Predicts $^{61}\mathrm{Ca}$ is $1n$-unbound and places the Ca $2n$ drip line out to $^{70,71}\mathrm{Ca}$ | **Broad agreement on Ca mode & $^{61}\mathrm{Ca}$:** Our post-AME2026 Two-Sided BMA independently places the Ca mode and median at **$N=50$ ($^{70}\mathrm{Ca}$)** and gives $73\%$ probability that $^{61}\mathrm{Ca}$ is $1n$-unbound ($p_{\mathrm{bound}}=27.0\%$), while retaining substantial upper-tail weight out to $N=56$ and the truncation-limited `UNEDF2` table boundary $N=58$. |
| **DRHBc Collaboration** (`arXiv:2610.04886`, Oct 2026) | Complete all-parity covariant continuum table (`PC-PK1`, 9,495 bound nuclei, $\sigma_{\mathrm{BE}}=1.444\text{ MeV}$) | Single deterministic relativistic EDF | Raw drip line systematically extended: $^{28}\mathrm{O}$, $^{33}\mathrm{F}$, $^{38}\mathrm{Ne}$, $^{41}\mathrm{Na}$, $^{44}\mathrm{Mg}$, $^{80}\mathrm{Ca}$, $^{98}\mathrm{Ni}$ | **Quantitatively diagnosed:** Two-sided censored evidence rejects raw `DRHBc` overbinding on light unbound nuclei ($\Delta\log Z_{\mathrm{unb}}=-7.83$, $w_{2\mathrm{s}}<10^{-4}$), illustrating why negative-existence constraints matter when incorporating continuum EDFs. |
| **Knight et al.** (`arXiv:2607.14039`, Jul 2026) | AME2020; $Z=46\text{--}52$ (Sn region only) | Heteroscedastic BMC treating $S_{1n}$ and $S_{2n}$ separately; no censored existence/non-existence likelihoods | Demonstrates heteroscedastic error modeling improves deep-extrapolation calibration in the Sn region | **Extended to $Z=11\text{--}30$ with coherent $S_{1n}/S_{2n}/S_{kn}$:** We confirm $A^{-\gamma}$ heteroscedasticity improves 10-year temporal NLPD (`-0.156` on $S_{1n}$, `-0.153` on $S_{2n}$) while enforcing $S_{2n}\equiv S_{1n}(N)+S_{1n}(N-1)$ identically and adding two-sided censored SMC conditioning (noting that two-sided weighting does not improve over uniform GP on LOMO RMSE or interior `2020->2026` $S_{2n}$). |
