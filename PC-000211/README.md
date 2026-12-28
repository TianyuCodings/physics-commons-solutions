# PC-211: Small-momentum-fraction gluons in nuclei

## Result

We establish quantitative, scheme-consistent $\overline{\mathrm{MS}}$ NLO bounds on the nuclear gluon modification ratio $R_g^A(x, Q^2) \equiv g_A(x, Q^2)/[A\,g_p(x, Q^2)]$ across longitudinal momentum fraction $x \in [10^{-5}, 10^{-2}]$, resolution scale $Q^2 \in [2.4, 100.0]\;\mathrm{GeV}^2$, and nuclear mass number $A \in \{12, 16, 56, 131, 197, 208\}$, by combining (i) 2-loop $\overline{\mathrm{MS}}$ singlet DGLAP and nonlinear GLR–MQ evolution, (ii) Woods–Saxon Kopeliovich–Levin–Potashnikova (KLP) geometric unitarity and convex linear-programming (LP) bounds, (iii) NLO perturbative QCD exclusive heavy vector-meson photoproduction amplitudes (Ivanov et al. Erratum 2015) evaluated across all five official LHAPDF6 global nPDF sets (`EPPS21`, `nNNPDF3.0`, `nCTEQ15HQ`, `TUJU21 NLO`, `TUJU21 NNLO`), and (iv) D'Agostini-free ($t_0$-covariance and multiplicative log-normal nuisance) tolerance-aware Paukkunen–Zurita Hessian profiling and Monte Carlo Bayesian reweighting incorporating the April 2026 CMS coherent $\Upsilon(1S)$ measurement (`arXiv:2604.05814`) and 2023–2025 LHC coherent $J/\psi$ datasets (`CMS 2023`, `ALICE 2023`, `ATLAS 2025`).

### 1. Unitarity-Evolved and Conditional Convex-LP Lower Bounds on $R_g^A(x, Q^2)$ in $\overline{\mathrm{MS}}$ NLO
The discretized 2-loop $\overline{\mathrm{MS}}$ singlet evolution propagator $U(Q^2 \leftarrow Q_0^2 = 2.4\;\mathrm{GeV}^2)$ has strictly non-negative entries in the gluon evolution rows ($U_{gq}(x, z) \ge 0$, $U_{gg}(x, z) \ge 0$ for all $x \le 10^{-2}$ and $Q^2 \in \{4.0, 22.4, 100.0\}\;\mathrm{GeV}^2$). Combining kernel positivity with exact Woods–Saxon KLP geometric unitarity at $Q_0^2 = 2.4\;\mathrm{GeV}^2$ (soft-Pomeron slope $\alpha' = 0.25\;\mathrm{GeV}^{-2}$ and HERA hard $J/\psi$ slope $\alpha' = 0.116\;\mathrm{GeV}^{-2}$) and DIS-constrained nuclear quark singlets yields nested **unconditional** (`q-only` and uncapped `KLP(nocap)`) and **conditional** (momentum-constrained `LP(pos+cap)` and `LP(KLP+cap)` under large-$x$ antishadowing/EMC upper caps $R_g^A \le 1.20/1.35/1.50$, plus large-$x$ matched `ev(KLPs/h)`) lower bounds at $x = 9.30 \times 10^{-4}$:

| Nucleus ($A$) | $Q^2\;[\mathrm{GeV}^2]$ | KLP soft ($2.4$) | KLP hard ($2.4$) | Quark-only floor ($g_A\equiv 0$) | Uncapped KLP+pos. floor | Cond. LP (pos+MSR+caps) | Cond. LP (KLP+MSR+caps) | DGLAP-evolved KLP soft | DGLAP-evolved KLP hard |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $^{12}\mathrm{C}$ (12) | 22.4 | 0.5895 | 0.6544 | 0.2455 | 0.5987 | 0.4849 | 0.7490 | **0.7778** | **0.8055** |
| $^{12}\mathrm{C}$ (12) | 100.0 | 0.5895 | 0.6544 | 0.2814 | 0.5928 | 0.5725 | 0.7803 | **0.8107** | **0.8334** |
| $^{16}\mathrm{O}$ (16) | 22.4 | 0.5140 | 0.5820 | 0.2442 | 0.5555 | 0.4845 | 0.7148 | **0.7354** | **0.7649** |
| $^{16}\mathrm{O}$ (16) | 100.0 | 0.5140 | 0.5820 | 0.2802 | 0.5552 | 0.5722 | 0.7533 | **0.7739** | **0.7982** |
| $^{56}\mathrm{Fe}$ (56) | 22.4 | 0.3476 | 0.4119 | 0.2371 | 0.4530 | 0.4817 | 0.6366 | **0.6366** | **0.6656** |
| $^{56}\mathrm{Fe}$ (56) | 100.0 | 0.3476 | 0.4119 | 0.2734 | 0.4649 | 0.5704 | 0.6916 | **0.6881** | **0.7122** |
| $^{131}\mathrm{Xe}$ (131) | 22.4 | 0.2607 | 0.3159 | 0.2304 | 0.3944 | 0.4791 | 0.5942 | **0.5811** | **0.6064** |
| $^{131}\mathrm{Xe}$ (131) | 100.0 | 0.2607 | 0.3159 | 0.2670 | 0.4127 | 0.5687 | 0.6583 | **0.6396** | **0.6608** |
| $^{197}\mathrm{Au}$ (197) | 22.4 | 0.2253 | 0.2763 | 0.2265 | 0.3691 | 0.4776 | 0.5766 | **0.5577** | **0.5813** |
| $^{197}\mathrm{Au}$ (197) | 100.0 | 0.2253 | 0.2763 | 0.2633 | 0.3901 | 0.5677 | 0.6446 | **0.6192** | **0.6390** |
| $^{208}\mathrm{Pb}$ (208) | 22.4 | 0.2278 | 0.2793 | 0.2259 | 0.3701 | 0.4774 | 0.5775 | **0.5589** | **0.5828** |
| $^{208}\mathrm{Pb}$ (208) | 100.0 | 0.2278 | 0.2793 | 0.2628 | 0.3910 | 0.5676 | 0.6453 | **0.6204** | **0.6404** |

Relaxing the conditional large-$x$ LP upper caps on $^{208}\mathrm{Pb}$ ($Q^2 = 22.4\;\mathrm{GeV}^2$) from nominal `1.20/1.35/1.50` (`pos=0.4774 / KLP=0.5775`) to `1.35/1.50/2.00` (`0.4281 / 0.5401`), `1.50/2.00/3.00` (`0.3735 / 0.4969`), or removing upper caps entirely (`0.2259 / 0.3701`, where the LP concentrates gluon momentum at $z \to 1$) demonstrates cleanly how the conditional LP bounds bridge the unconditional floors (`0.2259` quark-only; `0.3701` uncapped KLP+positivity) to the large-$x$-matched DGLAP-evolved KLP bound (`0.5589`). A conservative $-10\%$ downward shift in the initial DIS quark singlet $\Omega_{\mathrm{Pb}}(x, 2.4\;\mathrm{GeV}^2)$ shifts the $^{208}\mathrm{Pb}$ quark-only floor by $-0.0226$ ($0.2259 \to 0.2033$) and the evolved KLP-soft bound from $0.5589 \to 0.5363$. Auditing the official global fits at $Q_0^2 = 2.4\;\mathrm{GeV}^2$ over $x \in [10^{-5}, 10^{-2}]$ shows that **45/200 (22.5%)** of `nNNPDF3.0` replicas have strictly negative nuclear gluons and **80/200 (40.0%)** violate KLP soft unitarity, while `EPPS21`'s downward 90% CL Hessian ellipsoid minimizing $S_{\Upsilon}(|y|<1)$ enters $R_g^{\mathrm{Pb}}(10^{-3}, 2.4) < 0$ ($-0.0240$ for the quadratic minimum on $\|\vec w\|_2=1$; $-0.2176$ along the asymmetric 90% CL lower direction).

### 2. Multi-Family NLO Evaluation Against CMS PRL 2026 Coherent $\Upsilon(1S)$ (`arXiv:2604.05814`)
Using the NLO data-driven photoproduction ratio $R'(W)R(W)$ at $\mu_F = \mu_R = m_b = M_\Upsilon/2 = 4.73\;\mathrm{GeV}$ (with $\mu \in [m_b/2, 2m_b]$ scale band evaluated on central member 0, Woods–Saxon radius uncertainty $1.13\%$, Shuvaev GPD skewness factor $-3.53\%$ to $-6.63\%$, and a D'Agostini-free multiplicative log-normal $\pm 20\%$ correlated $\gamma p$ impulse-approximation baseline nuisance parameter $\ln\alpha \sim \mathcal{N}(0, 0.20^2)$ motivated by our finding that Kryshen's HERA IA baseline is $26.55\;\mu\mathrm{b}$ under Eskola's radius $R_{\mathrm{Pb}}=6.494\;\mathrm{fm}$ and $25.42\;\mu\mathrm{b}$ under De Vries $R_{\mathrm{Pb}}=6.624\;\mathrm{fm}$, exceeding CMS's implied IA baseline $21.32\;\mu\mathrm{b}$ in $|y|<1$ by factors of $1.245$ and $1.192$, and $278.4\;\mathrm{nb}$ vs. CMS's $213.8\;\mathrm{nb}$, ratio $1.302$, at $W=217.92\;\mathrm{GeV}$):

| Global nPDF set | $S_\Upsilon(|y|<1)$ ($\mu=m_b$, 90% CL) | Scale band $[\mu=2m_b,\,m_b/2]$ | $S_\Upsilon(1<|y|<2.4)$ (90% CL) | Pull vs. CMS $0.25 \pm 0.07$ | Log-normal $\pm 20\%$ IA pull (vs. CMS / vs. Kryshen IA) |
|---|---:|---:|---:|---:|---:|
| **TUJU21 (NNLO)** | $0.920^{+0.187}_{-0.147}$ | $[0.898,\,0.954]$ | $0.943^{+0.187}_{-0.149}$ | **$5.91\sigma$** | **$4.23\sigma$ / $5.10\sigma$** |
| **TUJU21 (NLO)** | $0.848^{+0.140}_{-0.116}$ | $[0.815,\,0.891]$ | $0.865^{+0.146}_{-0.125}$ | **$6.03\sigma$** | **$4.03\sigma$ / $4.93\sigma$** |
| **nCTEQ15HQ (NLO)** [19-pair asym.] | $0.730^{+0.171}_{-0.109}$ | $[0.688,\,0.817]$ | $0.737^{+0.198}_{-0.127}$ | **$4.97\sigma$** | **$3.45\sigma$ / $4.32\sigma$** |
| *(nCTEQ15HQ under LHAPDF `symm38`)* | *$0.730 \pm 0.256$* | *$[0.688,\,0.817]$* | — | *$2.81\sigma$* | *$2.59\sigma$ / —* |
| **nNNPDF3.0 (NLO)** | $0.479^{+0.114}_{-0.091}$ | $[0.442,\,0.576]$ | $0.509^{+0.098}_{-0.107}$ | **$2.75\sigma$** | **$2.01\sigma$ / $2.81\sigma$** |
| **EPPS21 (NLO)** | $0.518^{+0.165}_{-0.301}$ | $[0.465,\,0.610]$ | $0.525^{+0.164}_{-0.281}$ | $1.37\sigma$* | $1.31\sigma$* / $1.62\sigma$* |

- **Weak-shadowing global fits (`TUJU21 NLO/NNLO`) are excluded at $5.9\text{--}6.0\sigma$** under CMS's published uncertainty, remaining strongly disfavored at **$4.03\text{--}4.23\sigma$** under a D'Agostini-free log-normal $\pm 20\%$ multiplicative IA nuisance parameter (and **$4.93\text{--}5.10\sigma$** when consistently normalized to Kryshen/Eskola's HERA IA baseline $26.55\;\mu\mathrm{b}$, where $5.33/26.55 = 0.201$). `nCTEQ15HQ` is disfavored at $4.97\sigma$ ($3.45\sigma$ with log-normal $\pm 20\%$ IA; $4.32\sigma$ vs. Kryshen IA) under its 19-pair asymmetric Hessian ($2.81\sigma$ / $2.59\sigma$ under LHAPDF's `symm38` convention, which double-counts the 19 pairs because its `.info` header sets `ErrorType: symmHessian`, while 10 of the 19 opposite-quark pairs exhibit one-sided gluon shifts).
- **Experimental exclusivity-veto systematic (`arXiv:2604.19879`)**: As recently highlighted by Dyndal and Harland-Lang (`arXiv:2604.19879`, April 2026), mid-rapidity hadrons from accompanying high-energy electromagnetic ion dissociation (EMD) can trigger experimental exclusivity vetoes (such as CMS's HF/two-track selection and ALICE's forward vetoes), biasing measured coherent UPC cross sections downward—most notably in ZDC neutron-tagged (`0nXn`/`XnXn`) $J/\psi$ measurements and as a subleading downward systematic in inclusive `AnAn` $\Upsilon(1S)$ production that lies well inside our $\pm 20\%$ (and $30\%$ sensitivity-scan) correlated normalization systematic.
- **0 of 200 `nNNPDF3.0` replicas reach the CMS central value $0.25$**: the minimum across all 200 replicas is $0.3142$, rising to $0.3652$ (90% CL $[0.402, 0.585]$) among positive replicas and $0.3865$ ($[0.420, 0.590]$) among KLP-safe replicas.
- *Refining CMS PRL 2026's conclusion*: `EPPS21`'s apparent $1.3\sigma$ consistency relies on its unphysical negative-gluon / KLP-violating lower Hessian tail ($R_g^{\mathrm{Pb}}(10^{-3}, 2.4) = -0.2176$ at $S_{\Upsilon} = 0.2170$).

### 3. Resolution of the Coherent $J/\psi \to \Upsilon(1S)$ $Q^2$-Evolution Paradox & Nonlinear GLR–MQ Test
- **Perturbative breakdown of LO-IA $J/\psi$**: Across the 9 ALICE 2023 energies ($W = 19.12\text{--}813.05\;\mathrm{GeV}$), the NLO coherent $J/\psi$ amplitude suffers severe LO/NLO gluon cancellation: quarks carry **$65.0\%\text{--}74.1\%$** of the amplitude for $W \ge 97\;\mathrm{GeV}$ (vs. only **$11.4\%$** for $\Upsilon(1S)$ at $\mu = m_b$), the scale variation over $\mu \in [1.55, 3.10]\;\mathrm{GeV}$ spans a factor of **$2.79\times$** in $R'R$ at $W = 124.7\;\mathrm{GeV}$ (vs. $\pm 7\%$ on $\sqrt{R'R}$ for $\Upsilon(1S)$), and its $\mu$-slope even flips sign between $W \le 31.5\;\mathrm{GeV}$ and $W \ge 97.1\;\mathrm{GeV}$. At $W = 24.55\text{--}31.53\;\mathrm{GeV}$ ($x = 9.7\times 10^{-3}\text{--}1.6\times 10^{-2}$), the NLO quark + antishadowing-gluon integral lifts `EPPS21` from LO $R_g(2.4) = 0.563\text{--}0.718$ to NLO $\sqrt{R'R}(\mu=2.39) = 0.994\text{--}1.045$, matching ALICE 2023 ($0.953\text{--}0.984$). Thus equating LO-IA $S_{\mathrm{Pb}}^{J/\psi}(x)$ with $\overline{\mathrm{MS}}$ NLO $R_g^{\mathrm{Pb}}(x, 2.4)$ introduces an artificial upward bias of $+0.25\text{ to }+0.45$ in $x \in [10^{-3}, 2\times 10^{-2}]$.
- **Quantitative linear DGLAP vs. nonlinear GLR–MQ test**: Evolving the empirical ALICE+CMS LO-IA $J/\psi$ $S_{\mathrm{Pb}}(x)$ linearly by NLO DGLAP from $Q_0^2 = 2.4\;\mathrm{GeV}^2$ predicts $S_\Upsilon(|y|<1) = \mathbf{0.7670}$ at $\mu = m_b$ (scale band $[0.7429, 0.8325]$; $0.7123$ even at the $-1\sigma$ $J/\psi$ envelope; $0.8014$ with ATLAS 2025 midrapidity), incompatible with CMS $0.25 \pm 0.07$ ($> 6.5\sigma$ without IA syst., $> 4.2\sigma$ even with log-normal $\pm 20\%$ IA). Saturating the KLP-soft unitarity floor at $Q_0^2 = 2.4\;\mathrm{GeV}^2$ with linear NLO DGLAP yields $S_\Upsilon(|y|<1) = \mathbf{0.2782}$ ($[0.2299, 0.3306]$; hard KLP $0.3074$ $[0.2583, 0.3584]$), placing the CMS central value directly on the linear-DGLAP unitarity floor. Conversely, enabling nonlinear NLO GLR–MQ gluon recombination (`arXiv:2211.14094`) from the positivity- and KLP-safe `EPPS21` central initial condition suppresses $S_\Upsilon(|y|<1)$ from $0.518$ down to **$\mathbf{0.3969}$** ($r_0 = 1.25\;\mathrm{fm}$, band $[0.3269, 0.5461]$) and **$\mathbf{0.3736}$** ($r_0 = 1.12\;\mathrm{fm}$, $[0.3022, 0.5321]$), within $\sim 1.0\text{--}1.5\sigma$ of CMS 2026 without violating positivity or unitarity.

### 4. Updated Posteriors on $R_g^A(x, Q^2)$ Across $(x, Q^2, A)$ (D'Agostini-Free Exact-NLO $\Upsilon(1S)$ Fit I) & Audit of LO-IA / $T=1$ Pitfalls
Profiling/reweighting with the clean NLO CMS 2026 $\Upsilon(1S)$ dataset alone using the **D'Agostini-free $t_0$ covariance prescription** (`arXiv:0912.2276`, evaluating the $\pm 20\%$ correlated IA, $\pm 5\%$ photon-flux, and $3.3\%$ lumi/BR/efficiency multiplicative systematics on the set-specific prior theory prediction) is statistically healthy (`EPPS21` $P/T = 0.008$, $\chi^2: 4.60 \to 4.03$; `nNNPDF3.0` $N_{\mathrm{eff}} = 145.1/200$ [GK], $167.2/200$ [BF], $117.6/155$ [positive], $92.9/120$ [KLP-safe], $\chi^2: 4.33 \to 2.81$) and agrees within $\le 0.003$ in $R_g^{\mathrm{Pb}}$ with an exact profiled/marginalized log-normal IA nuisance calculation (`EPPS21` $0.741$ vs. $0.742$; `nNNPDF3.0 pos` $0.728$ vs. $0.731$). By contrast, evaluating multiplicative IA errors on the measured data (naive D'Agostini covariance) biases $R_g^{\mathrm{Pb}}$ further downward by $-0.012\text{ to }-0.015$ (`EPPS21` $0.730$; `nNNPDF3.0 pos` $0.716$, $N_{\mathrm{eff}} = 66.7$). Under primary D'Agostini-free Fit I (robust across $\mathrm{IA} \in [0\%, 30\%]$ and $\mu \in [m_b/2, 2m_b]$):

- **$^{208}\mathrm{Pb}$ at $x = 10^{-3}$ (90% CL)**:
  - $Q^2 = 22.4\;\mathrm{GeV}^2$: `EPPS21` $0.752^{+0.094}_{-0.177} \to \mathbf{0.742^{+0.102}_{-0.172}}$ (linear PZ: $0.743 \pm 0.104$, width $\times 0.97$); `nNNPDF3.0` $0.749^{+0.069}_{-0.067} \to \mathbf{0.728^{+0.051}_{-0.075}}$ (all), **$\mathbf{0.731^{+0.048}_{-0.053}}$** (positive, 26% narrower), **$\mathbf{0.736^{+0.043}_{-0.052}}$** (KLP-safe); combined physical bound with linear-DGLAP KLP-soft floor: **$R_g^{\mathrm{Pb}}(10^{-3}, 22.4\;\mathrm{GeV}^2) \in [0.559,\, 0.845]$** (positivity-filtered `nNNPDF3.0` core: $[0.679,\, 0.779]$).
  - $Q^2 = 100.0\;\mathrm{GeV}^2$: `EPPS21` $\mathbf{0.804^{+0.074}_{-0.128}}$ ($[0.675, 0.878]$); `nNNPDF3.0` $\mathbf{0.800^{+0.035}_{-0.054}}$ (all) / **$\mathbf{0.800^{+0.037}_{-0.041}}$** (pos, $[0.759, 0.837]$); KLP-soft DGLAP floor $0.6204$.
  - $Q^2 = 2.4\;\mathrm{GeV}^2, x = 10^{-4}$: Without positivity filtering, CMS $\Upsilon(1S)$ upweights negative `nNNPDF3.0` replicas, pulling the 90% CL lower edge down to **$-1.487$**; positivity/KLP filtering restores a sharp physical band **$[+0.133, 0.491]$** (positive) / **$[+0.272, 0.502]$** (KLP-safe).
- **Correlated $A$-dependence at $x = 10^{-3}, Q^2 = 22.4\;\mathrm{GeV}^2$ (and $100\;\mathrm{GeV}^2$)**: While `EPPS21` ($0.742$) and positivity-filtered `nNNPDF3.0` ($0.731$) converge at $^{208}\mathrm{Pb}$, they diverge strongly at light nuclei: for $^{16}\mathrm{O}$, `EPPS21` propagates Pb suppression rigidly down to **$0.796^{+0.120}_{-0.224}$** ($0.842^{+0.092}_{-0.172}$ at $100\;\mathrm{GeV}^2$), whereas positivity-filtered `nNNPDF3.0` retains **$0.966^{+0.089}_{-0.116}$** ($0.973^{+0.071}_{-0.107}$ at $100\;\mathrm{GeV}^2$), with KLP-soft DGLAP floor **$0.7354$** ($0.7739$ at $100\;\mathrm{GeV}^2$).
- **LO-IA $J/\psi$ incompatibility & $T=1$ tolerance-omission audit**: Attempting a joint LO-IA $J/\psi$ + NLO $\Upsilon(1S)$ fit (Fit II, 17 points) causes severe tension (`EPPS21` $\chi^2/17 = 184.7$, $P/T = 1.241$; `nNNPDF3.0` catastrophic weight collapse $N_{\mathrm{eff}} = 1.2/200$), pulls $R_g^{\mathrm{Pb}}$ *upward* ($0.752 \to 0.812$ at $Q^2=22.4$; $0.388 \to 0.560$ at $Q^2=2.4$, further to $0.592$ if ALICE midrapidity is replaced by ATLAS 2025), and omitting the Hessian tolerance ($T=1$ instead of $T=33$, as in `arXiv:2502.09063`) artificially shrinks the 90% CL width at $Q^2 = 2.4$ by an extra factor of **$2.4\times$** ($\times 0.17$ vs. $\times 0.42$).

---

## Claim

improvement of the published record

This work advances the published record on PC-211 by deriving the first Woods–Saxon KLP + 2-loop $\overline{\mathrm{MS}}$ DGLAP and conditional Convex-LP multi-nucleus lower bounds across $A=12\text{--}208$, performing the first complete five-family NLO evaluation and D'Agostini-free, tolerance-aware profiling/reweighting of the April 2026 CMS coherent $\Upsilon(1S)$ measurement with full correlated systematics, and resolving the coherent $J/\psi \to \Upsilon(1S)$ $Q^2$-evolution paradox (quantifying both NLO $J/\psi$ quark-dominance bias and nonlinear NLO GLR–MQ recombination). It is explicitly not a full solution: direct collider $p\mathrm{O}/\mathrm{OO}$ nPDF fits and future Electron–Ion Collider ($eA$ DIS) measurements remain necessary to eliminate the remaining $A$-interpolation spread at light/intermediate nuclei ($^{12}\mathrm{C}\text{--}^{131}\mathrm{Xe}$) and conclusively separate extreme linear-DGLAP shadowing from nonlinear saturation.

---

## Which open part

Physics Commons PC-211 (`partially_resolved`, kind: `numerical_bound`) asks for the small-$x$ nuclear-to-proton gluon ratio $R_g^A(x, Q)$ in a common factorization scheme ($\overline{\mathrm{MS}}$), its variation with $(x, Q, A)$, and quantitative bounds distinguishing gluon dynamics (leading-twist shadowing vs. nonlinear recombination/saturation). As documented in `arXiv:2602.15928` (§2), `arXiv:2604.05814`, and `arXiv:2610.13633`, four specific open gaps persisted as of late 2026:
1. **Unphysical negative/unitarity-violating small-$x$ lower tails** in official global nPDF fits (`EPPS21`, `nNNPDF3.0`) at $Q^2 \lesssim 4\;\mathrm{GeV}^2$ and the lack of NLO DGLAP-evolved unitarity lower bounds across $A = 12\text{--}208$.
2. **Absence of any multi-family NLO evaluation or global-fit assimilation of the April 2026 CMS coherent $\Upsilon(1S)$ measurement (`arXiv:2604.05814`)**, which probes $x \sim 10^{-3}$ at the highest coherent-UPC scale reached to date ($Q^2 = 22.4\;\mathrm{GeV}^2$) and exhibits stronger suppression than every global nPDF central prediction.
3. **Unresolved $J/\psi \to \Upsilon(1S)$ $Q^2$-evolution tension** between Run 2/3 coherent $J/\psi$ extractions (including the $\sim 3.5\sigma$ ATLAS 2025 vs. ALICE 2021/2023 midrapidity $d\sigma/dy$ discrepancy) and CMS 2026 $\Upsilon(1S)$, together with the unquantified perturbative reliability of LO-IA $J/\psi$ reweighting (`arXiv:2502.09063`).
4. **Quantification of how heavy-ion ($^{208}\mathrm{Pb}$) UPC constraints propagate (or fail to propagate) across $A \in \{12, 16, 56, 131, 197, 208\}$** under analytic vs. neural-network $A$-parametrizations.

Our work directly addresses gaps (1)–(3) quantitatively and maps the exact residual $A$-interpolation uncertainty in (4).

---

## Derivation

### 1. 2-Loop $\overline{\mathrm{MS}}$ Singlet DGLAP & Nonlinear GLR–MQ Evolution (`verify.py` Section 1)
We solve the coupled $\overline{\mathrm{MS}}$ singlet evolution equations for $\Omega(x, Q^2) = x\Sigma(x, Q^2)$ and $G(x, Q^2) = x g(x, Q^2)$ (per nucleon):
$$\frac{\partial}{\partial \ln Q^2}\begin{pmatrix}\Omega \\ G\end{pmatrix} = \left[\frac{\alpha_s(Q^2)}{2\pi} P^{(0)} + \left(\frac{\alpha_s(Q^2)}{2\pi}\right)^2 P^{(1)}\right] \otimes \begin{pmatrix}\Omega \\ G\end{pmatrix} - \delta_{\mathrm{GLR}}\frac{A\,\alpha_s^2(Q^2)}{R_A^2 Q^2}\begin{pmatrix}\frac{27}{160}\,G^2(x, Q^2) \\ \frac{81}{16}\int_x^1 \frac{dz}{z}\,G^2(z, Q^2)\end{pmatrix},$$
using the exact Furmanski–Petronzio / Ellis–Stirling–Webber LO and NLO $\overline{\mathrm{MS}}$ singlet splitting functions $P_{ij}^{(0,1)}(z)$ (independently cross-checked to $\le 5 \times 10^{-13}$ against `PEGASUS` `hep-ph/0408244` Mellin moments for $N=2,4,6,8$) in variable-flavor-number evolution across $m_b = 4.75\;\mathrm{GeV}$ and the Mueller–Qiu / Rausch–Guzey–Klasen (`arXiv:2211.14094`, Eq. 2) nonlinear recombination kernel with $R_A = r_0 A^{1/3}$ ($r_0 \in \{1.12, 1.25\}\;\mathrm{fm}$, taking consistent Pb/proton ratios with $A=1, R_p = r_0$ for the proton). Exact $N=2$ Mellin momentum conservation $\int_0^1 dz\,z\,[P_{qq}+P_{gq}] = \int_0^1 dz\,z\,[P_{qg}+P_{gg}] = 0$ is verified numerically to $\le 4.5 \times 10^{-13}$ at both $n_f=4$ and $n_f=5$. Discretizing the convolution on a 96-point logarithmic $x$-grid ($x \in [10^{-6}, 1]$) with 8-point Gauss–Legendre panel integration reproduces official `HOPPET`-evolved LHAPDF6 `CT18ANLO` and `EPPS21` grids from $Q_0^2 = 2.4 \to 4.0, 22.4, 100.0\;\mathrm{GeV}^2$ to $0.02\%\text{--}0.43\%$ in $xg_p$ and $|\Delta R_g^{\mathrm{Pb}}| \le 0.0006$, and reproduces the `arXiv:2211.14094` $^{197}\mathrm{Au}$ GLR–MQ benchmark ($Q = 2 \to 10\;\mathrm{GeV}, x = 10^{-5}$: $-8.3\%$ quark, $-14.9\%$ gluon vs. published $-10\%$ quark, $-14\%$ to $-15\%$ gluon).

### 2. Woods–Saxon KLP Geometric Unitarity & Conditional Convex-LP DGLAP Lower Bounds (`verify.py` Section 2)
For each nucleus $A \in \{12, 16, 56, 131, 197, 208\}$ with De Vries et al. 2pF/3pF Woods–Saxon density $\rho_A(r) = \rho_0[1+w(r/R)^2]/[1+\exp((r-R)/d)]$ normalized to $\int d^3r\,\rho_A = A$ and thickness $T_A(b) = \int_{-\infty}^\infty dz\,\rho_A(\sqrt{b^2+z^2})$, the KLP transverse-overlap unitarity bound (`arXiv:0811.2210`, Eqs. 9–10) gives:
$$R_{g,\mathrm{unit}}^A(x, Q_0^2) = \frac{1}{A\,\sigma_N^{\mathrm{eff}}(x)}\int_0^\infty 2\pi b\,db\left\{1 - \left[1 - \frac{\sigma_N^{\mathrm{eff}}(x)}{A}T_A(b)\right]^A\right\}, \qquad \sigma_N^{\mathrm{eff}}(x) = \pi(\hbar c)^2\big[4 B_0 + 8\alpha'\ln(1/x)\big],$$
evaluated for both the conservative soft-Pomeron slope ($B_0 = 4.0\;\mathrm{GeV}^{-2}, \alpha' = 0.25\;\mathrm{GeV}^{-2}$) and the HERA exclusive $J/\psi$ hard slope ($B_0 = 4.15\;\mathrm{GeV}^{-2}, \alpha' = 0.116\;\mathrm{GeV}^{-2}$, `arXiv:2404.17476`). Because `EPPS21` does not distribute a native $^{131}\mathrm{Xe}$ LHAPDF6 grid, its $^{131}\mathrm{Xe}$ initial singlet/gluon baseline in Section 2 is constructed consistently on the same `CT18A`/`EPPS21` foundation by linear interpolation in $A^{1/3}$ between $^{56}\mathrm{Fe}$ and $^{197}\mathrm{Au}$ (while native `nNNPDF3.0` $^{131}\mathrm{Xe}$ grids are used directly in Section 7).

Computing the $2n \times 2n$ linear NLO DGLAP propagator $U(Q^2 \leftarrow Q_0^2)$ via 4th-order Runge–Kutta verifies numerically that $\min_{x \le 10^{-2}, z} U_{gq}(x, z) = 0$ and $\min_{x \le 10^{-2}, z} U_{gg}(x, z) = 0$ (non-negative gluon-production rows). Setting $G_A \equiv 0$ gives the unconditional quark-radiation floor (`q-only`); setting $G_A(z) = R_{g,\mathrm{unit}}^A(z) G_p(z)$ for $z < 0.05$ and $G_A(z) = 0$ for $z \ge 0.05$ gives the unconditional uncapped KLP+positivity floor (`KLP(nocap)`). For any initial nuclear gluon $G_A(z, Q_0^2) \ge L(z)$ carrying the nucleus's published gluon momentum fraction $M_{g,A}(Q_0^2) = \int_0^1 G_A(z, Q_0^2)\,dz$ (conservative relative to $1 - M_{q,A}$, since `EPPS21` LHAPDF6 grids have a $\sim 2\%$ residual $\int_0^1(G_A+\Omega_A)\,dz \approx 0.980$) and subject to conditional large-$x$ antishadowing/EMC upper caps $G_A(z, Q_0^2) \le U_{\mathrm{cap}}(z)$ (nominal $1.20\,G_p$ for $z<0.05$, $1.35\,G_p$ for $0.05 \le z < 0.25$, $1.50\,G_p$ for $z \ge 0.25$, explicitly audited against relaxed caps `1.35/1.50/2.00`, `1.50/2.00/3.00`, and uncapped), the minimum of $R_g^A(x, Q^2)$ under linear NLO DGLAP is the unique global optimum of the convex linear program:
$$\min_{G_A} \frac{U_{gg}(x,\cdot)\cdot G_A + U_{gq}(x,\cdot)\cdot \Omega_A}{G_p(x, Q^2)} \quad \text{s.t.}\quad L(z) \le G_A(z) \le U_{\mathrm{cap}}(z),\quad \sum_j w_j^{\mathrm{trap}} G_A(z_j) = M_{g,A}(Q_0^2),$$
solved to machine optimality via `scipy.optimize.linprog(method="highs")`. Setting $L(z) = 0$ gives `LP(pos+cap)`; setting $L(z) = R_{g,\mathrm{unit}}^A(z) G_p(z)$ for $z < 0.05$ gives `LP(KLP+cap)`; and evolving $G_A(z, Q_0^2) = R_{g,\mathrm{unit}}^A(z) G_p(z)$ ($z < 0.05$) matched to $G_A^{\mathrm{central}}$ ($z \ge 0.05$) gives `ev(KLPs)` / `ev(KLPh)`.

### 3. NLO Exclusive Photoproduction Kernel & Data-Driven UPC Observables (`verify.py` Sections 3–5)
We implement the exact Ivanov–Schäfer–Szymanowski–Krasnikov (`hep-ph/0401131`, Erratum 2015) NLO gluon and quark-singlet hard-scattering amplitudes $\mathcal{I}_g(\xi, \mu_F, \mu_R)$ and $\mathcal{I}_q(\xi, \mu_F)$ in the forward-GPD limit ($H_g(x, \xi) = xg(x), H_q^S(x, \xi) = \sum_{q=u,d,s,c}[q(x)+\bar q(x)]$, matching `arXiv:2203.11613` and `arXiv:2303.03007`), with $y = (x-\xi)/(2\xi)$ and $\xi = M_V^2/(2W^2 - M_V^2)$:
$$\mathcal{I}_g = \int_{-1/2}^{y_{\max}} \frac{dy}{y(1+y)}\left[\alpha_s(\mu_R) + \frac{\alpha_s^2(\mu_R)}{4\pi}f_g(y)\right] F^g(\xi(1+2y)), \qquad \mathcal{I}_q = \frac{\alpha_s^2(\mu_R) C_F}{\pi}\int_{-1/2}^{y_{\max}} \frac{dy}{1+2y}f_q(y)\, x\Sigma(\xi(1+2y)).$$
To eliminate float64 catastrophic cancellation among the $O(1/y^2)$ terms in $f_g(y)$ near the $Q\bar Q$ Coulomb threshold $y \to 0$ (where $f_g(y) \sim c_{-1}/\sqrt{-y} + \text{logs}$), we separate the closed-form $\ln^2(-y)$ and $\ln(-y)$ coefficients and extract the holomorphic Puiseux expansion of $t\cdot f_{g,\mathrm{rem}}(-t^2)$ ($t = \sqrt{-y}$) via 64-point Cauchy FFT on $|t| = 0.32$ for $|y| < 0.06$, deforming the constant $F(\xi)$ piece onto the upper semicircle $y = \delta e^{i\theta}$ ($\theta: \pi \to 0$) and subtracting $F(\xi)$ along $[-\delta, +\delta]$. Contour $\delta$-independence between $\delta = 0.02$ and $0.08$ holds to $2.17 \times 10^{-6}$ on smooth test functions and $3.47 \times 10^{-5}$ on the embedded `CT18ANLO` spline.

Following Eskola et al. (`arXiv:2303.03007`, Eqs. 17–20), the rapidity-binned coherent nuclear suppression factor is computed via the data-driven NLO ratio:
$$S_V(\Delta y) = \frac{\int_{\Delta y} dy \sum_{\pm} \left[k_\pm \frac{dN_\gamma^{\mathrm{Pb}}}{dk_\pm}\right] \sigma_{\mathrm{IA}}(\gamma\mathrm{Pb}\to V\mathrm{Pb}; W_\pm)\,\frac{|\mathcal{I}_g^{\mathrm{Pb}}(W_\pm) + \mathcal{I}_q^{\mathrm{Pb}}(W_\pm)|^2}{|\mathcal{I}_g^{p}(W_\pm) + \mathcal{I}_q^{p}(W_\pm)|^2}}{\int_{\Delta y} dy \sum_{\pm} \left[k_\pm \frac{dN_\gamma^{\mathrm{Pb}}}{dk_\pm}\right] \sigma_{\mathrm{IA}}(\gamma\mathrm{Pb}\to V\mathrm{Pb}; W_\pm)},$$
with exact Glauber-convolved Weizsäcker–Williams photon flux $k\,dN_\gamma^{\mathrm{Pb}}/dk$ ($\sigma_{NN} = 90\;\mathrm{mb}$), exact Woods–Saxon form-factor integral $\int_{|t_{\min}|}^{0.35} dt\,|F_{\mathrm{Pb}}(-t)|^2$ (evaluated at Eskola's radius $R_{\mathrm{Pb}} = 1.12 A^{1/3} - 0.86 A^{-1/3} = 6.494\;\mathrm{fm}$ and cross-checked against De Vries $6.624 \pm 0.035\;\mathrm{fm}$), and Kryshen's HERA $\gamma p \to \Upsilon p$ parametrization (`arXiv:2303.03007`, Eq. 18). This reproduces `arXiv:2303.03007` Fig. 6 at $y=0$ to $\sim 1.5\%$ ($16.97, 14.48, 12.91\;\mu\mathrm{b}$ for $\mu = m_b/2, m_b, 2m_b$ vs. $\sim 17.2, 14.7, 13.1\;\mu\mathrm{b}$). GPD skewness corrections are audited explicitly via the Shuvaev ratio $[R_g(\lambda_{\mathrm{Pb}})/R_g(\lambda_p)]^2$ with $R_g(\lambda) = 2^{2\lambda+3}\Gamma(\lambda+5/2)/[\sqrt{\pi}\,\Gamma(\lambda+4)]$, giving modest $-3.53\%$ to $-6.63\%$ downward shifts across all four families.

### 4. D'Agostini-Free Tolerance-Aware Hessian Profiling & Bayesian Reweighting (`verify.py` Sections 6–7)
For Hessian sets (`EPPS21` $N_{\mathrm{eig}}=24, T=33$; `nCTEQ15HQ` $N_{\mathrm{eig}}=19$ true pairs, $T=35$; `TUJU21 NLO/NNLO` $N_{\mathrm{eig}}=16, T=50$), we implement both the linear and nonlinear quadratic Paukkunen–Zurita equations (`arXiv:1402.6623`, §3, Eqs. 3.1–3.16):
$$\chi^2_{\mathrm{new}}(\vec w) = T \sum_{k=1}^{N_{\mathrm{eig}}} w_k^2 + \big(\vec y(\vec w) - \vec y_{\mathrm{exp}}\big)^T C^{-1}\big(\vec y(\vec w) - \vec y_{\mathrm{exp}}\big), \qquad y_i(\vec w) = y_i[S_0] + \sum_k \big(D_{ik}^{(1)} w_k + D_{ik}^{(2)} w_k^2\big),$$
monitoring the compatibility penalty $P = T\|\vec w^{\min}\|_2^2$ ($P/T \ll 1$ compatible; $P/T \gtrsim 1$ tension) and propagating rotated 90% CL eigenvectors $\delta\vec w^{(k)} = \pm \hat v^{(k)}\sqrt{T/\hat\epsilon_k}$ coherently to every nucleus $A \in \{12, 16, 56, 131, 197, 208\}$. For `nNNPDF3.0` ($N_{\mathrm{rep}} = 200$ correlated Pb+$p$ replicas, pairing nuclear replica $k$ with proton replica $k$), we compute both Giele–Keller ($\omega_k \propto e^{-\chi_k^2/2}$) and Ball–Forte ($\omega_k \propto (\chi_k^2)^{(N_{\mathrm{dat}}-1)/2} e^{-\chi_k^2/2}$) weights, effective sample size $N_{\mathrm{eff}} = \exp(-\sum_k p_k \ln p_k)$, midpoint-CDF 90% CL quantiles, and positivity- / KLP-filtered posteriors.

To avoid D'Agostini downward bias (`arXiv:0912.2276`) when fitting multiplicative normalization systematics to strongly suppressed data ($S_\Upsilon = 0.25 \ll S_{\mathrm{th}}$), our primary Fit I covariance matrix evaluates all multiplicative correlated systematics on `CMS 2026` $\Upsilon(1S)$—luminosity/BR/efficiency ($3.3\%$), photon flux ($5\%$), and $\gamma p$ IA baseline ($\pm 20\%$, audited at $0\%$ and $30\%$)—using the set-specific prior theory vector $y_{t_0}$, cross-checked explicitly against exact marginalized/profiled log-normal IA nuisance likelihoods ($\ln\alpha \sim \mathcal{N}(0, 0.20^2)$). Experimental covariance matrices for the Fit II diagnostic include the exact published $6\times 6$ `CMS 2023` total covariance (Jacobian-propagated to $R_g^{\mathrm{Pb}}$ plus residual IA), the full 5-source `ALICE 2023` correlation structure, and a $10\%$ correlated NLO/skewness systematic on LO-IA $J/\psi$ points (`arXiv:2305.19060`, §6.3).

---

## Verification

`/workspace/submission/PC-000211/verify.py` is 100% self-contained (Python 3 stdlib + `numpy` + `scipy` only; zero network calls; zero external file I/O; raw published LHAPDF6 knots packed as pure JSON + `float32` binary with SHA-256 provenance hashes and zero `pickle`, plus verbatim HEPData tables). Executed from `/tmp` (`cd /tmp && python3 /workspace/submission/PC-000211/verify.py`), it reproduces every number above and passes all assertions in **5.79 seconds** with exit code `0`:

```text
==========================================================================
PC-000211 STANDALONE VERIFICATION SUITE (NO NETWORK, NO EXTERNAL FILES)
Loaded 29 official LHAPDF6 grid provenance hashes + 4 HEPData datasets.
==========================================================================

[1] EXACT NLO MS-bar SPLITTING FUNCTIONS, DGLAP EVOLUTION & GLR-MQ BENCHMARKS
  Momentum conservation LO  (nf=4): M2(qq+gq)=+0.00e+00, M2(qg+gg)=+4.44e-16
  Momentum conservation NLO (nf=4): M2(qq+gq)=-4.54e-13, M2(qg+gg)=+2.00e-13
  Momentum conservation LO  (nf=5): M2(qq+gq)=+0.00e+00, M2(qg+gg)=+0.00e+00
  Momentum conservation NLO (nf=5): M2(qq+gq)=-4.18e-13, M2(qg+gg)=+4.26e-13
  DGLAP Q0^2=2.4 -> Q^2=4.0   at x=1e-3: xg_p err=0.02%, Rg=0.5714 vs LHAPDF=0.5708 (diff=+0.0006)
  DGLAP Q0^2=2.4 -> Q^2=22.4  at x=1e-3: xg_p err=0.22%, Rg=0.7528 vs LHAPDF=0.7524 (diff=+0.0004)
  DGLAP Q0^2=2.4 -> Q^2=100.0 at x=1e-3: xg_p err=0.43%, Rg=0.8114 vs LHAPDF=0.8108 (diff=+0.0005)
  NLO GLR-MQ Au197 (2->10 GeV, x=1e-5): dSigma=-8.3%, dg=-14.9% (2211.14094 ref: -10%, -14% to -15%)

[2] MODEL-INDEPENDENT KLP UNITARITY & NLO-DGLAP / CONVEX-LP LOWER BOUNDS (A = 12..208)
  Kernel positivity Q^2=4.0  : min U_gq(x<=0.01)=+0.00e+00, min U_gg(x<=0.01)=+0.00e+00
  Kernel positivity Q^2=22.4 : min U_gq(x<=0.01)=+0.00e+00, min U_gg(x<=0.01)=+0.00e+00
  Kernel positivity Q^2=100.0: min U_gq(x<=0.01)=+0.00e+00, min U_gg(x<=0.01)=+0.00e+00
  Multi-nucleus bounds at x=9.30e-04 (exact KLP at 2.4 + NLO DGLAP evolved):
  Nuc   | Q2    | KLP_s(2.4) | KLP_h(2.4) | q-only  | KLP(nocap) | LP(pos+cap) | LP(KLP+cap) | ev(KLPs) | ev(KLPh)
  C12   | 22.4  |     0.5895 |     0.6544 |  0.2455 |     0.5987 |      0.4849 |      0.7490 |   0.7778 |   0.8055
  C12   | 100.0 |     0.5895 |     0.6544 |  0.2814 |     0.5928 |      0.5725 |      0.7803 |   0.8107 |   0.8334
  O16   | 22.4  |     0.5140 |     0.5820 |  0.2442 |     0.5555 |      0.4845 |      0.7148 |   0.7354 |   0.7649
  O16   | 100.0 |     0.5140 |     0.5820 |  0.2802 |     0.5552 |      0.5722 |      0.7533 |   0.7739 |   0.7982
  Fe56  | 22.4  |     0.3476 |     0.4119 |  0.2371 |     0.4530 |      0.4817 |      0.6366 |   0.6366 |   0.6656
  Fe56  | 100.0 |     0.3476 |     0.4119 |  0.2734 |     0.4649 |      0.5704 |      0.6916 |   0.6881 |   0.7122
  Xe131 | 22.4  |     0.2607 |     0.3159 |  0.2304 |     0.3944 |      0.4791 |      0.5942 |   0.5811 |   0.6064
  Xe131 | 100.0 |     0.2607 |     0.3159 |  0.2670 |     0.4127 |      0.5687 |      0.6583 |   0.6396 |   0.6608
  Au197 | 22.4  |     0.2253 |     0.2763 |  0.2265 |     0.3691 |      0.4776 |      0.5766 |   0.5577 |   0.5813
  Au197 | 100.0 |     0.2253 |     0.2763 |  0.2633 |     0.3901 |      0.5677 |      0.6446 |   0.6192 |   0.6390
  Pb208 | 22.4  |     0.2278 |     0.2793 |  0.2259 |     0.3701 |      0.4774 |      0.5775 |   0.5589 |   0.5828
  Pb208 | 100.0 |     0.2278 |     0.2793 |  0.2628 |     0.3910 |      0.5676 |      0.6453 |   0.6204 |   0.6404
  Pb208 LP cap sensitivity (Q^2=22.4): 1.20/1.35/1.50: pos=0.4774/KLP=0.5775 | 1.35/1.50/2.00: pos=0.4281/KLP=0.5401 | 1.50/2.00/3.00: pos=0.3735/KLP=0.4969 | uncapped: pos=0.2259/KLP=0.3701
  Quark-singlet -10% sensitivity (Pb208, Q^2=22.4): q-only 0.2259->0.2033, ev(KLPs) 0.5589->0.5363

[3] EXACT COMPLEX-CONTOUR NLO PHOTOPRODUCTION BENCHMARKS & J/psi vs. Upsilon(1S)
  Complex-contour delta-independence (0.02 vs 0.08): analytic=2.17e-06, CT18 spline=3.47e-05
  Coherent J/psi exact NLO sqrt(R'R) vs ALICE 2023 (EPPS21):
  W [GeV] | x_LO     | ALICE23 | LO Rg(2.4) | mu=1.55 | mu=2.00 | mu=2.39 | mu=3.10 | q-share(2.0)
    19.12 | 2.62e-02 |  0.9322 |     0.9043 |  1.3029 |  1.0793 |  0.9757 |  0.8803 |        38.0%
    24.55 | 1.59e-02 |  0.9843 |     0.7179 |  1.4101 |  1.1224 |  0.9937 |  0.8566 |        47.4%
    31.53 | 9.65e-03 |  0.9534 |     0.5626 |  1.4534 |  1.1572 |  1.0452 |  0.8979 |        57.3%
    97.11 | 1.02e-03 |  0.6741 |     0.3879 |  0.6591 |  0.8258 |  0.8880 |  0.9508 |        74.1%
   124.69 | 6.17e-04 |  0.6427 |     0.4054 |  0.5458 |  0.7768 |  0.8441 |  0.9113 |        73.4%
   160.10 | 3.74e-04 |  0.5915 |     0.4263 |  0.4760 |  0.7424 |  0.8099 |  0.8769 |        72.4%
   493.14 | 3.94e-05 |  0.5040 |     0.5021 |  0.4353 |  0.6694 |  0.7243 |  0.7768 |        67.2%
   633.21 | 2.39e-05 |  0.4656 |     0.5114 |  0.4437 |  0.6607 |  0.7126 |  0.7623 |        66.1%
   813.05 | 1.45e-05 |  0.4674 |     0.5184 |  0.4513 |  0.6530 |  0.7019 |  0.7488 |        65.0%
  Coherent Upsilon(1S) exact NLO at W=217.92 GeV (EPPS21):
    mu=m_b/2 (2.37 GeV): R'R=0.6093 (sqrt=0.7806), q-share=13.6%
    mu=m_b   (4.73 GeV): R'R=0.5199 (sqrt=0.7210), q-share=11.4%
    mu=2m_b  (9.46 GeV): R'R=0.4633 (sqrt=0.6807), q-share=22.6%

[4] ALL FIVE GLOBAL nPDF FAMILIES VS CMS PRL 2026 COHERENT Upsilon(1S) + SYSTEMATICS
  IA Baseline Discrepancy (|y|<1): Kryshen(R=6.494)=26.55 ub / DeVries(6.624)=25.42 ub vs CMS implied=21.32 ub (ratios=1.245/1.192)
  IA Baseline Discrepancy (W=217.92 GeV): Kryshen=278.4 nb vs CMS implied=213.8 nb (ratio=1.302)
  Eskola (2303.03007) Fig. 6 y=0 benchmark: m_b/2=16.97, m_b=14.48, 2m_b=12.91 ub (ref: ~17.2, ~14.7, ~13.1)
  EPPS21 (NLO)    : S_bin1=0.518+0.165-0.301 [scale 0.465..0.610] | S_bin2=0.525+0.164-0.281 | pull=1.37σ (logN 20% IA: 1.31σ; vs Kryshen IA: 1.62σ)
  nNNPDF3.0 (NLO) : S_bin1=0.479+0.114-0.091 [scale 0.442..0.576] | S_bin2=0.509+0.098-0.107 | pull=2.75σ (logN 20% IA: 2.01σ; vs Kryshen IA: 2.81σ)
  nCTEQ15HQ (NLO) : S_bin1=0.730+0.171-0.109 [scale 0.688..0.817] | S_bin2=0.737+0.198-0.127 | pull=4.97σ (logN 20% IA: 3.45σ; vs Kryshen IA: 4.32σ)
  TUJU21 (NLO)    : S_bin1=0.848+0.140-0.116 [scale 0.815..0.891] | S_bin2=0.865+0.146-0.125 | pull=6.03σ (logN 20% IA: 4.03σ; vs Kryshen IA: 4.93σ)
  TUJU21 (NNLO)   : S_bin1=0.920+0.187-0.147 [scale 0.898..0.954] | S_bin2=0.943+0.187-0.149 | pull=5.91σ (logN 20% IA: 4.23σ; vs Kryshen IA: 5.10σ)
  nCTEQ15HQ LHAPDF symm38 check: S_bin1=0.730±0.256 (pull=2.81σ, logN 20% IA: 2.59σ)
  Woods-Saxon R_Pb ±0.035 fm IA shift (|y|<1): 25.42 -> 25.13 ub (1.13%)
  Shuvaev GPD skewness EPPS21    : [Rg(lam_Pb)/Rg(lam_p)]^2 = 0.9502 (-4.98%)
  Shuvaev GPD skewness nNNPDF3.0 : [Rg(lam_Pb)/Rg(lam_p)]^2 = 0.9337 (-6.63%)
  Shuvaev GPD skewness nCTEQ15HQ : [Rg(lam_Pb)/Rg(lam_p)]^2 = 0.9647 (-3.53%)
  Shuvaev GPD skewness TUJU21NLO : [Rg(lam_Pb)/Rg(lam_p)]^2 = 0.9599 (-4.01%)
  nNNPDF3.0 audit: 45/200 neg, 80/200 <KLP | min S_bin1: all=0.3142, pos=0.3652 (90%CL [0.402,0.585]), KLP=0.3865 ([0.420,0.590])
  EPPS21 90% CL lower tail audit: quad-min S_bin1=0.3122 -> Rg(1e-3,2.4)=-0.0240; asym-lower S_bin1=0.2170 -> Rg(1e-3,2.4)=-0.2176 (NEGATIVE!)

[5] J/psi -> Upsilon(1S) Q^2-EVOLUTION TEST (LINEAR NLO DGLAP VS NONLINEAR GLR-MQ)
  --- Scale mu = m_b/2 (2.37 GeV) ---
    Zero gluon (x<0.05) + DGLAP     : S_bin1=0.1865, S_bin2=0.2043
    KLP soft unitarity  + DGLAP     : S_bin1=0.3306, S_bin2=0.3524
    KLP hard unitarity  + DGLAP     : S_bin1=0.3584, S_bin2=0.3803
    ALICE+CMS J/psi     + DGLAP     : S_bin1=0.8325, S_bin2=0.8698
    ALICE+CMS -1sigma   + DGLAP     : S_bin1=0.7752, S_bin2=0.8089
    ATLAS 2025 midrap   + DGLAP     : S_bin1=0.8570, S_bin2=0.8808
    ALICE+CMS J/psi     + GLR(1.25) : S_bin1=0.7213, S_bin2=0.7631
    EPPS21 central      + GLR(1.25) : S_bin1=0.5461, S_bin2=0.5606
    EPPS21 central      + GLR(1.12) : S_bin1=0.5321, S_bin2=0.5466
  --- Scale mu = m_b (4.73 GeV) ---
    Zero gluon (x<0.05) + DGLAP     : S_bin1=0.1410, S_bin2=0.1354
    KLP soft unitarity  + DGLAP     : S_bin1=0.2782, S_bin2=0.2770
    KLP hard unitarity  + DGLAP     : S_bin1=0.3074, S_bin2=0.3061
    ALICE+CMS J/psi     + DGLAP     : S_bin1=0.7670, S_bin2=0.8156
    ALICE+CMS -1sigma   + DGLAP     : S_bin1=0.7123, S_bin2=0.7554
    ATLAS 2025 midrap   + DGLAP     : S_bin1=0.8014, S_bin2=0.8281
    ALICE+CMS J/psi     + GLR(1.25) : S_bin1=0.5477, S_bin2=0.6139
    EPPS21 central      + GLR(1.25) : S_bin1=0.3969, S_bin2=0.4093
    EPPS21 central      + GLR(1.12) : S_bin1=0.3736, S_bin2=0.3865
  --- Scale mu = 2m_b (9.46 GeV) ---
    Zero gluon (x<0.05) + DGLAP     : S_bin1=0.0997, S_bin2=0.1083
    KLP soft unitarity  + DGLAP     : S_bin1=0.2299, S_bin2=0.2447
    KLP hard unitarity  + DGLAP     : S_bin1=0.2583, S_bin2=0.2726
    ALICE+CMS J/psi     + DGLAP     : S_bin1=0.7429, S_bin2=0.7982
    ALICE+CMS -1sigma   + DGLAP     : S_bin1=0.6872, S_bin2=0.7383
    ATLAS 2025 midrap   + DGLAP     : S_bin1=0.7743, S_bin2=0.8122
    ALICE+CMS J/psi     + GLR(1.25) : S_bin1=0.4978, S_bin2=0.5802
    EPPS21 central      + GLR(1.25) : S_bin1=0.3269, S_bin2=0.3815
    EPPS21 central      + GLR(1.12) : S_bin1=0.3022, S_bin2=0.3577

[6] EXACT PAUKKUNEN-ZURITA PROFILING & nNNPDF3.0 REWEIGHTING (FIT I, FIT II, T=1 BUG)
  --- FIT I: Clean Exact-NLO CMS 2026 Upsilon(1S) ONLY (D'Agostini-free t0 cov, ±20% IA, ±5% flux) ---
    EPPS21 (T=33)   : chi2  4.60-> 4.03 (P/T=0.008) | Rg(1e-3,22.4): 0.752+0.094-0.177 -> 0.742+0.102-0.172
    nCTEQ15HQ (T=35): chi2  8.48-> 8.38 (P/T=0.001) | Rg(1e-3,22.4): 0.880+0.097-0.065 -> 0.878+0.094-0.065
    TUJU21 NLO(T=50): chi2 10.14-> 9.96 (P/T=0.002) | Rg(1e-3,22.4): 0.929+0.066-0.058 -> 0.927+0.069-0.053
    TUJU21 NNLO(50) : chi2 11.00->10.71 (P/T=0.003) | Rg(1e-3,22.4): 0.963+0.080-0.067 -> 0.959+0.079-0.066
    nNNPDF3.0 (GK all): chi2  4.33-> 2.81 (Neff=145.1/200) | Rg(1e-3,22.4): 0.749+0.069-0.067 -> 0.728+0.051-0.075
    nNNPDF3.0 (BF all): chi2      -> 3.17 (Neff=167.2/200) | -> 0.733+0.048-0.060
    nNNPDF3.0 (GK pos): chi2      -> 3.01 (Neff=117.6/155) | -> 0.731+0.048-0.053
    nNNPDF3.0 (GK KLP): chi2      -> 3.34 (Neff= 92.9/120) | -> 0.736+0.043-0.052
    IA-nuisance cross-check (Rg at 1e-3, 22.4):
      Exact logN IA (20%): EPPS21=0.741 (alpha=0.698) | nNNPDF3.0 pos=0.728+0.051-0.053 (Neff=110.3)
      Naive D'Agostini   : EPPS21=0.730+0.100-0.183 | nNNPDF3.0 pos=0.716+0.036-0.043 (Neff=66.7)
    EPPS21 linear PZ: Rg(1e-3,22.4) = 0.743 ± 0.104 (prior symm ±0.108, ratio x0.97)
    EPPS21 Fit I sensitivity (t0 cov: IA syst & scale mu):
      mu=m_b, IA=0%   : chi2 16.56->10.20, P/T=0.086 | Rg(1e-3,22.4)=0.720+0.097-0.193
      mu=m_b, IA=20%  : chi2  4.60-> 4.03, P/T=0.008 | Rg(1e-3,22.4)=0.742+0.102-0.172
      mu=m_b, IA=30%  : chi2  2.54-> 2.37, P/T=0.002 | Rg(1e-3,22.4)=0.747+0.103-0.168
      mu=m_b/2,IA=20% : chi2  6.44-> 6.01, P/T=0.006 | Rg(1e-3,22.4)=0.744+0.107-0.172
      mu=2m_b, IA=20% : chi2  3.51-> 2.98, P/T=0.008 | Rg(1e-3,22.4)=0.743+0.102-0.170
  --- FIT II (LO-IA J/psi + NLO Upsilon) Incompatibility & T=1 Bug Diagnostic ---
    EPPS21 Fit II (T=33): chi2/17 326.4->184.7, P/T=1.241 | ATLAS-mid P/T=1.221
    nNNPDF3.0 Fit II    : chi2/17 -> 42.1, Neff=1.2/200 (SEVERE WEIGHT COLLAPSE!)
    Rg(1e-3, 2.4): Prior=0.388+0.288-0.610 | FitII(T=33)=0.560+0.124-0.250 (x0.42) | ATLAS=0.592 | Buggy(T=1)=0.605+0.034-0.122 (x0.17)
    Rg(1e-3,22.4): FitII(T=33)=0.812+0.047-0.099 vs Buggy(T=1)=0.796+0.029-0.056

[7] CORRELATED A-DEPENDENCE PROPAGATION (CLEAN FIT I, A = 12..208) & MASTER BOUNDS
  --- x = 1e-3, Q^2 = 22.4 GeV^2 (90% CL) ---
  Nuc   | EPPS21 prior -> FitI            | nNNPDF3.0 prior -> FitI (all)   | nNNPDF3.0 pos+FitI      
  C12   | 0.808±0.172 -> 0.801+0.124-0.228 | 0.986±0.092 -> 0.987+0.063-0.090 | 0.979+0.069-0.098       
  O16   | 0.804±0.168 -> 0.796+0.120-0.224 | 0.978±0.120 -> 0.978+0.080-0.111 | 0.966+0.089-0.116       
  Fe56  | 0.781±0.146 -> 0.773+0.103-0.197 | 0.930±0.219 -> 0.923+0.224-0.190 | 0.918+0.176-0.190       
  Xe131 | (not in EPPS21)                 | 0.852±0.217 -> 0.840+0.270-0.230 | 0.845+0.236-0.184       
  Au197 | 0.754±0.135 -> 0.744+0.101-0.171 | 0.773±0.077 -> 0.748+0.089-0.085 | 0.749+0.065-0.084       
  Pb208 | 0.752±0.136 -> 0.742+0.102-0.172 | 0.749±0.068 -> 0.728+0.051-0.075 | 0.731+0.048-0.053       
  --- x = 1e-3, Q^2 = 100.0 GeV^2 (90% CL) ---
  Nuc   | EPPS21 prior -> FitI            | nNNPDF3.0 prior -> FitI (all)   | nNNPDF3.0 pos+FitI      
  C12   | 0.851±0.132 -> 0.846+0.095-0.176 | 0.989±0.078 -> 0.989+0.053-0.079 | 0.983+0.051-0.090       
  O16   | 0.848±0.129 -> 0.842+0.092-0.172 | 0.984±0.098 -> 0.978+0.074-0.093 | 0.973+0.071-0.107       
  Fe56  | 0.831±0.111 -> 0.825+0.077-0.150 | 0.947±0.179 -> 0.943+0.180-0.170 | 0.930+0.147-0.164       
  Xe131 | (not in EPPS21)                 | 0.884±0.178 -> 0.874+0.211-0.178 | 0.881+0.190-0.145       
  Au197 | 0.812±0.099 -> 0.804+0.073-0.128 | 0.829±0.061 -> 0.811+0.067-0.064 | 0.813+0.047-0.066       
  Pb208 | 0.811±0.099 -> 0.804+0.074-0.128 | 0.815±0.051 -> 0.800+0.035-0.054 | 0.800+0.037-0.041       

  Pb208 Clean Fit I Posterior across (x, Q^2) [90% CL]:
    Q^2 =   2.4 GeV^2:
      x=1e-5: EPPS21 [+0.190,0.675] (c=0.506) | nNNPDF3.0 all[-0.392,1.144] pos[+0.192,0.595] klp[+0.245,0.599]
      x=1e-4: EPPS21 [+0.020,0.693] (c=0.454) | nNNPDF3.0 all[-1.487,0.494] pos[+0.133,0.491] klp[+0.272,0.502]
      x=1e-3: EPPS21 [-0.235,0.687] (c=0.356) | nNNPDF3.0 all[+0.004,0.517] pos[+0.190,0.535] klp[+0.271,0.541]
      x=1e-2: EPPS21 [+0.260,0.726] (c=0.558) | nNNPDF3.0 all[+0.365,0.694] pos[+0.398,0.695] klp[+0.457,0.708]
    Q^2 =  22.4 GeV^2:
      x=1e-5: EPPS21 [+0.491,0.780] (c=0.676) | nNNPDF3.0 all[+0.635,0.723] pos[+0.635,0.705] klp[+0.633,0.697]
      x=1e-4: EPPS21 [+0.522,0.809] (c=0.705) | nNNPDF3.0 all[+0.658,0.722] pos[+0.660,0.718] klp[+0.665,0.721]
      x=1e-3: EPPS21 [+0.571,0.845] (c=0.742) | nNNPDF3.0 all[+0.653,0.779] pos[+0.679,0.779] klp[+0.683,0.779]
      x=1e-2: EPPS21 [+0.782,0.927] (c=0.879) | nNNPDF3.0 all[+0.792,0.911] pos[+0.794,0.901] klp[+0.792,0.901]
    Q^2 = 100.0 GeV^2:
      x=1e-5: EPPS21 [+0.561,0.810] (c=0.720) | nNNPDF3.0 all[+0.695,0.764] pos[+0.694,0.748] klp[+0.693,0.744]
      x=1e-4: EPPS21 [+0.607,0.839] (c=0.754) | nNNPDF3.0 all[+0.721,0.776] pos[+0.723,0.777] klp[+0.723,0.775]
      x=1e-3: EPPS21 [+0.675,0.878] (c=0.804) | nNNPDF3.0 all[+0.746,0.835] pos[+0.759,0.837] klp[+0.755,0.837]
      x=1e-2: EPPS21 [+0.860,0.970] (c=0.933) | nNNPDF3.0 all[+0.873,0.958] pos[+0.869,0.950] klp[+0.854,0.953]

  Positivity-filtering necessity at Pb208 (x=1e-4, Q^2=2.4) under Fit I:
    nNNPDF3.0 all replicas: [-1.487, 0.494] (UNPHYSICAL NEGATIVE BLOW-UP!)
    nNNPDF3.0 positive    : [+0.133, 0.491]
    nNNPDF3.0 KLP-safe    : [+0.272, 0.502]

==========================================================================
ALL ASSERTIONS PASSED SUCCESSFULLY in 5.79 seconds (exit 0).
==========================================================================
```

---

## Sources

Every source listed below was directly accessed and verified during this investigation:

1. M. A. C. Lamont, *"Measuring the gluon distribution in nuclei at an Electron-Ion Collider,"* DESY-PROC-2014-04/44 (2014), pp. 242–245. DOI: `10.3204/DESY-PROC-2014-04/44`, URL: `https://www-library.desy.de/preparch/desy/proc/proc14-04/44.pdf`
2. F. Jonas, C. Loizides, A. Mazeliauskas, P. Paakkinen, N. Strangmann, *"A compendium of cold-nuclear matter baseline predictions in light-ion collisions,"* Eur. Phys. J. C (2026). arXiv: `2602.15928`, URL: `https://arxiv.org/abs/2602.15928`
3. DOE/NSF Nuclear Science Advisory Committee, *A New Era of Discovery: The 2023 Long Range Plan for Nuclear Science* (2023), §3.4.1.4, pp. 42–43. URL: `https://nuclearsciencefuture.org/wp-content/uploads/2024/03/23-G06476-2024-LRP-8.5x11-pcg-v1.5-3.14.24.pdf`
4. CMS Collaboration, *"Observation of nuclear suppression in coherent $\Upsilon(1S)$ photoproduction off heavy nuclei at the LHC,"* Phys. Rev. Lett. (2026). DOI: `10.1103/ll3f-l5xv`, arXiv: `2604.05814`, URL: `https://arxiv.org/abs/2604.05814`; HEPData record DOI: `10.17182/hepdata.165283`, URL: `https://www.hepdata.net/record/165283`
5. CMS Collaboration, *"Probing Small Bjorken-$x$ Nuclear Gluonic Structure via Coherent $J/\psi$ Photoproduction in Ultraperipheral Pb-Pb Collisions at $\sqrt{s_{\mathrm{NN}}} = 5.02\;\mathrm{TeV}$,"* Phys. Rev. Lett. 131 (2023) 262301. arXiv: `2303.16984`, URL: `https://arxiv.org/abs/2303.16984`; HEPData record DOI: `10.17182/hepdata.138867`, URL: `https://www.hepdata.net/record/138867`
6. ALICE Collaboration, *"Energy dependence of coherent photonuclear production of $J/\psi$ mesons in ultra-peripheral Pb-Pb collisions at $\sqrt{s_{\mathrm{NN}}} = 5.02\;\mathrm{TeV}$,"* JHEP 10 (2023) 119. arXiv: `2305.19060`, URL: `https://arxiv.org/abs/2305.19060`; HEPData record: `https://www.hepdata.net/record/ins2666011`
7. ATLAS Collaboration, *"Measurement of coherent exclusive $J/\psi \to \mu^+\mu^-$ production in ultraperipheral Pb+Pb collisions at $\sqrt{s_{\mathrm{NN}}} = 5.36\;\mathrm{TeV}$ with the ATLAS detector,"* (2025). arXiv: `2509.04135`, URL: `https://arxiv.org/abs/2509.04135`; HEPData record: `https://www.hepdata.net/record/ins2966819`
8. ALICE Collaboration, *"Exclusive dimuon production and coherent charmonium photoproduction at forward rapidity in ultra-peripheral Pb–Pb collisions at $\sqrt{s_{\mathrm{NN}}} = 5.36\;\mathrm{TeV}$,"* (2026). arXiv: `2605.13569`, URL: `https://arxiv.org/abs/2605.13569`; HEPData record: `https://www.hepdata.net/record/ins3155120`
9. K. J. Eskola, P. Paakkinen, H. Paukkunen, C. A. Salgado, *"EPPS21: A global QCD analysis of nuclear PDFs,"* Eur. Phys. J. C 82 (2022) 413. arXiv: `2112.12462`, URL: `https://arxiv.org/abs/2112.12462`; Official LHAPDF6 grids (`EPPS21nlo_CT18Anlo_*`, `CT18ANLO`): `https://lhapdfsets.web.cern.ch/current/`
10. R. Abdul Khalek, R. Gauld, T. Giani, E. R. Nocera, T. R. Rabemananjara, J. Rojo, *"nNNPDF3.0: evidence for a modified partonic structure in heavy nuclei,"* Eur. Phys. J. C 82 (2022) 507. arXiv: `2201.12363`, URL: `https://arxiv.org/abs/2201.12363`; Official LHAPDF6 grids (`nNNPDF30_nlo_as_0118_*`): `https://lhapdfsets.web.cern.ch/current/`
11. P. Duwentäster, T. Ježo, M. Klasen, K. Kovařík, A. Kusina, K. F. Muzakka, F. I. Olness, R. Ruiz, I. Schienbein, J. Y. Yu, *"Impact of heavy quark and quarkonium data on nuclear gluon PDFs,"* Phys. Rev. D 105 (2022) 114043 (`nCTEQ15HQ`). arXiv: `2204.09982`, URL: `https://arxiv.org/abs/2204.09982`; Official LHAPDF6 grids (`nCTEQ15HQ_FullNuc_*`): `https://lhapdfsets.web.cern.ch/current/`
12. I. Helenius, M. Walt, W. Vogelsang, *"NNLO nuclear parton distribution functions with electroweak-boson production data from the LHC,"* Phys. Rev. D 105 (2022) 094031 (arXiv: `2112.11904`) & DIS2022 proceedings *"TUJU21: nuclear PDFs with electroweak-boson data at NNLO"* (arXiv: `2207.04654`, URL: `https://arxiv.org/abs/2207.04654`); Official LHAPDF6 grids (`TUJU21_nlo_*`, `TUJU21_nnlo_*`): `https://lhapdfsets.web.cern.ch/current/`
13. nCTEQ Collaboration (K. Greve, T. Ježo, A. Kusina, J. Wissmann, M. Klasen, F. I. Olness et al.), *"nCTEQ26 nuclear parton distribution functions,"* (Oct 2026). arXiv: `2610.13633`, URL: `https://arxiv.org/abs/2610.13633`
14. D. Yu. Ivanov, A. Schäfer, L. Szymanowski, G. Krasnikov, *"Exclusive photoproduction of a heavy vector meson in QCD,"* Eur. Phys. J. C 34 (2004) 297 & Erratum Eur. Phys. J. C 75 (2015) 75. arXiv: `hep-ph/0401131`, URL: `https://arxiv.org/abs/hep-ph/0401131`
15. K. J. Eskola, C. A. Flett, V. Guzey, T. Löytäinen, H. Paukkunen, *"Exclusive $J/\psi$ photoproduction in ultraperipheral Pb+Pb collisions at the LHC to next-to-leading order perturbative QCD,"* Phys. Rev. C 106 (2022) 035202 (arXiv: `2203.11613`), *"Next-to-leading order perturbative QCD predictions for exclusive $J/\psi$ photoproduction in oxygen-oxygen and lead-lead collisions at the LHC,"* Phys. Rev. C 107 (2023) 044912 (arXiv: `2210.16048`), and *"Predictions for exclusive $\Upsilon$ photoproduction in ultraperipheral $\mathrm{Pb}+\mathrm{Pb}$ collisions at the LHC at next-to-leading order in perturbative QCD,"* Eur. Phys. J. C 83 (2023) 758 (arXiv: `2303.03007`, URL: `https://arxiv.org/abs/2303.03007`)
16. B. Z. Kopeliovich, E. Levin, I. K. Potashnikova, I. Schmidt, *"Unitarity bound for gluon shadowing,"* Phys. Rev. C 79 (2009) 044904. arXiv: `0811.2210`, URL: `https://arxiv.org/abs/0811.2210`
17. J. Rausch, V. Guzey, M. Klasen, *"Numerical evaluation of the nonlinear GLR-MQ evolution equations for nuclear parton distribution functions,"* Phys. Rev. D 107 (2023) 054003. arXiv: `2211.14094`, URL: `https://arxiv.org/abs/2211.14094`
18. H. Paukkunen, P. Zurita, *"PDF reweighting in the Hessian matrix approach,"* JHEP 12 (2014) 100. arXiv: `1402.6623`, URL: `https://arxiv.org/abs/1402.6623`
19. R. D. Ball, L. Del Debbio, S. Forte, A. Guffanti, J. I. Latorre, J. Rojo, M. Ubiali (NNPDF Collaboration), *"Fitting Parton Distribution Data with Multiplicative Normalization Uncertainties,"* JHEP 05 (2010) 075. arXiv: `0912.2276`, URL: `https://arxiv.org/abs/0912.2276`
20. V. Guzey, M. Strikman, *"Nuclear suppression of coherent $J/\psi$ photoproduction in heavy-ion UPCs and leading twist nuclear shadowing,"* Phys. Rev. C 110 (2024) 015201. arXiv: `2404.17476`, URL: `https://arxiv.org/abs/2404.17476`
21. P. Lu, Z. Tang, X. Wu, W. Zha, *"Probing Gluon Shadowing in Heavy Nuclei through Bayesian Reweighting of $J/\psi$ Photoproduction in Ultra-Peripheral Collisions,"* (Feb 2025). arXiv: `2502.09063`, URL: `https://arxiv.org/abs/2502.09063`
22. M. Dyndal, L. A. Harland-Lang, *"A First Account of the Impact of Ion Electromagnetic Dissociation on Event Exclusivity in Ultraperipheral LHC Collisions,"* (April 2026). arXiv: `2604.19879`, URL: `https://arxiv.org/abs/2604.19879`
23. M. Klasen, H. Paukkunen, *"Nuclear PDFs After the First Decade of LHC Data,"* Ann. Rev. Nucl. Part. Sci. 74 (2024). arXiv: `2311.00450`, URL: `https://arxiv.org/abs/2311.00450`
24. P. Paakkinen, V. Guzey, *"Nuclear parton distributions and nuclear shadowing,"* (June 2026). arXiv: `2606.08830`, URL: `https://arxiv.org/abs/2606.08830`
25. T. Ježo, A. Kusina, F. I. Olness, *"Global Analysis of Nuclear Parton Distribution Functions,"* (Dec 2026). arXiv: `2612.25767`, URL: `https://arxiv.org/abs/2612.25767`

---

## Comparison with known results

### 1. Earlier GitHub Submissions (`OpenRSI-Foundation/physics-commons`)
Searching `OpenRSI-Foundation/physics-commons` on 2026-12-27 for `"[PC-211]"`, `"PC-211"`, `"PC-000211"`, and `"gluon shadowing"` returned **zero earlier submissions** for PC-211 / PC-000211.

### 2. Quantitative Comparison with the Best Published Results

| Topic / Published Benchmark | Best Published Result (exact values) | What Is Genuinely New Here |
|---|---|---|
| **Global nPDF bounds on $R_g^{\mathrm{Pb}}(10^{-3}, Q^2)$ (90% CL)** | `EPPS21` (`2112.12462`): $0.388^{+0.288}_{-0.610}$ ($2.4$), $0.752^{+0.094}_{-0.177}$ ($22.4$), $0.811^{+0.069}_{-0.129}$ ($100$); `nNNPDF3.0` (`2201.12363`): $0.411\,[0.134, 0.603]$ ($2.4$, negative at $x \le 10^{-4}$), $0.749^{+0.069}_{-0.067}$ ($22.4$), $0.815 \pm 0.051$ ($100$); `nCTEQ15HQ` (`2204.09982`): $0.880^{+0.097}_{-0.065}$ ($22.4$); `TUJU21 NLO/NNLO` (`2207.04654`): $0.929$/$0.963$ ($22.4$); `nCTEQ26` (`2610.13633`): $0.74\text{--}0.79 \pm 0.06$ ($Q^2=4$, omits UPCs). | First D'Agostini-free assimilation of **CMS PRL 2026 coherent $\Upsilon(1S)$ (`2604.05814`)** via exact NLO amplitudes: shifts `EPPS21` to $0.742^{+0.102}_{-0.172}$ ($22.4$) / $0.804^{+0.074}_{-0.128}$ ($100$) and `nNNPDF3.0` to $0.728^{+0.051}_{-0.075}$ (all) / **$0.731^{+0.048}_{-0.053}$** (positivity-filtered, 26% narrower) at $22.4\;\mathrm{GeV}^2$ and **$0.800^{+0.037}_{-0.041}$** at $100\;\mathrm{GeV}^2$; **excludes `TUJU21 NLO/NNLO` at $5.9\text{--}6.0\sigma$** ($4.03\text{--}4.23\sigma$ under a log-normal $\pm 20\%$ multiplicative IA nuisance parameter vs. CMS IA; $4.93\text{--}5.10\sigma$ vs. Kryshen IA) and disfavors `nCTEQ15HQ` at $4.97\sigma$ ($3.45\sigma$ log-normal IA, 19-pair asymmetric Hessian). |
| **Unitarity lower bounds on $R_g^A(x, Q^2)$** | Kopeliovich et al. (`0811.2210`, Eqs. 9–10): geometric bound at fixed low scale $Q_0^2 \sim 2\;\mathrm{GeV}^2$, compared only to obsolete EPS08; never evolved via 2-loop $\overline{\mathrm{MS}}$ DGLAP or Convex-LP across modern nPDFs. | Establishes numerically non-negativity of the 2-loop $\overline{\mathrm{MS}}$ gluon evolution kernel rows $U_{gq}, U_{gg} \ge 0$ ($x \le 10^{-2}$), deriving **Woods–Saxon KLP + NLO DGLAP unconditional and conditional Convex-LP lower bounds** across all 6 nuclei $A = 12..208$ (for $^{208}\mathrm{Pb}$ at $22.4\;\mathrm{GeV}^2$: $0.2259$ quark-only, $0.3701$ uncapped KLP+positivity, $0.5775$ conditional LP with caps, $0.5589$ DGLAP-evolved KLP-soft; for $^{16}\mathrm{O}$: $0.5555$ uncapped / $0.7354$ evolved KLP-soft). Exposes that 45/200 (80/200) `nNNPDF3.0` replicas violate positivity (KLP unitarity) at $2.4\;\mathrm{GeV}^2$. |
| **CMS PRL 2026 $\Upsilon(1S)$ (`2604.05814`) & Eskola et al. (`2303.03007`)** | `2303.03007` computed data-driven NLO $\Upsilon(1S)$ predictions for `EPPS21` prior to data; CMS (`2604.05814`) compared visually only to `EPPS21`/`EPS09`, concluding NLO pQCD is consistent within large nPDF uncertainties, and omitted IA baseline uncertainty from its quoted $S_\Upsilon = 0.25 \pm 0.07$. | Extends exact NLO evaluation to **all five global sets**, identifies a **$19\text{--}25\%$ IA normalization discrepancy** between Kryshen's HERA baseline ($26.55\;\mu\mathrm{b}$ at $R=6.494\;\mathrm{fm}$ / $25.42\;\mu\mathrm{b}$ at $R=6.624\;\mathrm{fm}$) and CMS's implied baseline ($21.32\;\mu\mathrm{b}$, and $278.4$ vs. $213.8\;\mathrm{nb}$ at $W=217.92\;\mathrm{GeV}$), accounts for EMD hadron-veto systematics (`2604.19879`), and **refines CMS's conclusion**: `EPPS21` reaches $S_\Upsilon = 0.25$ *only* in its unphysical negative-gluon tail ($R_g(10^{-3}, 2.4) = -0.2176$), while 0/200 `nNNPDF3.0` replicas reach $0.25$ (min positive $0.3652$). |
| **Coherent $J/\psi$ LO-IA reweighting (`2502.09063`) & $Q^2$-evolution (`2211.14094`, `2404.17476`)** | Lu–Tang–Wu–Zha (`2502.09063`) reweighted `EPPS21`/`nCTEQ15` with Run 1–2 LO-IA $J/\psi$ using unscaled $T=1$ replica weights ($R_g^{\mathrm{Pb}}(10^{-4}, 2.4) \approx 0.60$); Rausch–Guzey–Klasen (`2211.14094`) computed NLO GLR–MQ on $^{197}\mathrm{Au}$ without testing against CMS 2026 $\Upsilon(1S)$. | Demonstrates quantitatively across all 9 `ALICE 2023` energies why LO-IA $J/\psi$ breaks down at NLO ($65\text{--}74\%$ quark share, $2.79\times$ scale swing, $+0.25\text{--}0.45$ upward bias in $x \in [10^{-3}, 2\times 10^{-2}]$), shows that linear NLO DGLAP evolution of LO-IA $J/\psi$ predicts $S_\Upsilon(|y|<1) = 0.7670$ ($[0.7429, 0.8325]$, strongly incompatible with CMS $0.25 \pm 0.07$), shows nonlinear NLO GLR–MQ from `EPPS21` lowers $S_\Upsilon$ to **$0.3969$** ($0.3736$ for $r_0=1.12\;\mathrm{fm}$), and exposes the **$2.4\times$ artificial width collapse** caused by omitting $T=33$ in `2502.09063`. |
| **Light-ion $A$-dependence (`2602.15928`)** | Jonas et al. (`2602.15928`, §2) catalogued prior $A$-interpolation differences at $Q^2=100\;\mathrm{GeV}^2$ (`EPPS21` $^{16}\mathrm{O}$: $0.848$, `nNNPDF3.0`: $0.984$) without UPC constraints or unitarity bounds. | Propagates CMS 2026 NLO $\Upsilon(1S)$ constraints coherently across $A = 12\text{--}208$: demonstrates that Pb UPC data tightens $^{208}\mathrm{Pb}$ into agreement (`EPPS21` $0.742$, `nNNPDF3.0` pos $0.731$ at $22.4\;\mathrm{GeV}^2$) while leaving $^{16}\mathrm{O}$ separated by $0.17$ (`EPPS21` $0.796^{+0.120}_{-0.224}$ vs. `nNNPDF3.0` pos $0.966^{+0.089}_{-0.116}$, both above the $^{16}\mathrm{O}$ DGLAP-KLP floor $0.7354$), quantifying the exact irreducible $A$-interpolation uncertainty awaiting LHC $p\mathrm{O}$/OO nPDF fits and the EIC. |


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-037 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
