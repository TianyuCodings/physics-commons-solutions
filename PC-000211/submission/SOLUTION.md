## Result

We establish quantitative, scheme-consistent $\overline{\mathrm{MS}}$ NLO constraints on the nuclear gluon modification ratio $R_g^A(x, Q^2) \equiv g_A(x, Q^2)/[A\,g_p(x, Q^2)]$ across longitudinal momentum fraction $x \in [10^{-5}, 10^{-2}]$, resolution scale $Q^2 \in [2.4, 100.0]\;\mathrm{GeV}^2$, and nuclear mass number $A \in \{12, 16, 56, 131, 197, 208\}$, by combining (i) 2-loop $\overline{\mathrm{MS}}$ singlet DGLAP and nonlinear GLR–MQ evolution, (ii) conditional Woods–Saxon Kopeliovich–Levin–Potashnikova (KLP) geometric unitarity and convex linear-programming (LP) lower bounds, (iii) full NLO perturbative QCD exclusive heavy vector-meson photoproduction amplitudes (Ivanov et al. Erratum 2015) evaluated across all five official LHAPDF6 global nPDF sets (`EPPS21`, `nNNPDF3.0`, `nCTEQ15HQ`, `TUJU21 NLO`, `TUJU21 NNLO`), and (iv) D'Agostini-free ($t_0$-covariance and multiplicative log-normal nuisance) tolerance-aware Paukkunen–Zurita Hessian profiling and Monte Carlo Bayesian reweighting incorporating the April 2026 CMS coherent $\Upsilon(1S)$ measurement (`arXiv:2604.05814`) and auditing 2023–2025 LHC coherent $J/\psi$ datasets (`CMS 2023`, `ALICE 2023`, `ATLAS 2025`).

### 1. Conditional NLO DGLAP / Convex-LP Lower Bounds on $R_g^A(x, Q^2)$ at $x = 9.30 \times 10^{-4}$ & Comparison with CMS
The discretized 2-loop $\overline{\mathrm{MS}}$ singlet evolution propagator $U(Q^2 \leftarrow Q_0^2 = 2.4\;\mathrm{GeV}^2)$ has strictly non-negative entries in the gluon evolution rows ($U_{gq}(x, z) \ge 0$, $U_{gg}(x, z) \ge 0$ for all $x \le 10^{-2}$ and $Q^2 \in \{4.0, 22.4, 100.0\}\;\mathrm{GeV}^2$). Combining kernel positivity with Woods–Saxon KLP geometric unitarity at $Q_0^2 = 2.4\;\mathrm{GeV}^2$ yields a nested hierarchy of **conditional** lower bounds evaluated at the evolution grid node **$x = 9.30 \times 10^{-4}$**. Every value in the table below is conditional and depends explicitly on:
- linear 2-loop $\overline{\mathrm{MS}}$ DGLAP evolution from $Q_0^2 = 2.4\;\mathrm{GeV}^2$, gluon positivity ($G_A \ge 0$), and the `CT18ANLO` free-proton baseline;
- the **`EPPS21` central nuclear quark singlet** $\Omega_A(z, 2.4\;\mathrm{GeV}^2)$ (with $^{131}\mathrm{Xe}$ constructed by $A^{1/3}$ interpolation between `EPPS21` $^{56}\mathrm{Fe}$ and $^{197}\mathrm{Au}$);
- the **KLP geometric unitarity model** (`arXiv:0811.2210`, Eqs. 9–10), De Vries Woods–Saxon nuclear geometry, and the assumed Pomeron slope (soft-Pomeron $\alpha' = 0.25\;\mathrm{GeV}^{-2}, B_0 = 4.0\;\mathrm{GeV}^{-2}$ vs. HERA hard $J/\psi$ slope $\alpha' = 0.116\;\mathrm{GeV}^{-2}, B_0 = 4.15\;\mathrm{GeV}^{-2}$, `arXiv:2404.17476`) applied for $z < 0.05$;
- for the linear-programming columns `LP(pos+cap)` and `LP(KLP+cap)`, the `EPPS21` central gluon momentum fraction $M_{g,A}(2.4\;\mathrm{GeV}^2)$ and **assumed large-$x$ upper caps** (nominal $R_g^A \le 1.20/1.35/1.50$ for $z < 0.05$, $0.05 \le z < 0.25$, $z \ge 0.25$);
- for the DGLAP-evolved KLP columns `ev(KLPs)` and `ev(KLPh)`, matching to the **`EPPS21` central nuclear gluon distribution $G_A^{\mathrm{EPPS21}}(z, 2.4\;\mathrm{GeV}^2)$ at $z \ge 0.05$**.

| Nucleus ($A$) | $Q^2\;[\mathrm{GeV}^2]$ | KLP soft ($2.4$) | KLP hard ($2.4$) | Cond. quark-only ($g_A\equiv 0$) | Cond. uncapped KLP ($g_A(z\ge 0.05)\equiv 0$) | Cond. LP (pos+MSR+caps) | Cond. LP (KLP+MSR+caps) | Cond. evolved KLP soft (`ev(KLPs)`) | Cond. evolved KLP hard (`ev(KLPh)`) |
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

- **Explicit sensitivity of the $^{208}\mathrm{Pb}$ conditional bounds ($x = 9.30 \times 10^{-4}, Q^2 = 22.4\;\mathrm{GeV}^2$)**:
  - *Large-$x$ LP upper caps*: relaxing from nominal `1.20/1.35/1.50` (`pos=0.4774 / KLP=0.5775`) to `1.35/1.50/2.00` (`0.4281 / 0.5401`), `1.50/2.00/3.00` (`0.3735 / 0.4969`), or removing upper caps entirely (`0.2259 / 0.3701`, where the LP pushes gluon momentum to $z \to 1$).
  - *$x \ge 0.05$ gluon matching in `ev(KLPs)`*: scaling the `EPPS21` central gluon at $x \ge 0.05$ by $0.85$ / $1.15$ shifts `ev(KLPs)` from `0.5589` to **`0.5306` / `0.5873`** ($\pm 0.0283$); replacing it with the unshadowed free-proton gluon $G_p(z \ge 0.05)$ gives **`0.5391`**; setting $G_A(z \ge 0.05) \equiv 0$ reproduces `KLP(nocap) = 0.3701`.
  - *Initial `EPPS21` quark singlet*: a $-10\%$ shift in $\Omega_{\mathrm{Pb}}(z, 2.4\;\mathrm{GeV}^2)$ lowers `q-only` from `0.2259` to `0.2033` and `ev(KLPs)` from `0.5589` to **`0.5363`**.
  - *Evaluation point $x$*: spline interpolation of `ev(KLPs)` from the grid node $x = 9.30 \times 10^{-4}$ (`0.5589`) to $x = 1.00 \times 10^{-3}$ gives `0.5602`, and to the CMS Table 2 LO momentum fraction $x_{\mathrm{LO}} = M_\Upsilon^2/W^2 = 1.88 \times 10^{-3}$ gives `0.5722`.
- **Direct comparison with the CMS value $R_g^{\mathrm{Pb}} = 0.55 \pm 0.12\;\text{(stat)} \pm 0.02\;\text{(syst)}$ (`arXiv:2604.05814`, Table 2)**:
  - At $|y| < 0.2$ ($W_{\gamma N}^{\mathrm{Pb}} = 217.92\;\mathrm{GeV}$, skewness $\xi = 9.43 \times 10^{-4}$, $\mu^2 = 22.4\;\mathrm{GeV}^2$), CMS reports $R_g^{\mathrm{Pb}}(x \approx 10^{-3}, \mu^2 = 22.4\;\mathrm{GeV}^2) = 0.55 \pm 0.12\;\text{(stat)} \pm 0.02\;\text{(syst)}$ ($\pm 0.122$ total experimental, excluding IA baseline uncertainty). Its central value **$0.55$ lies just below our conditional evolved KLP-soft floor `0.5589`** (by $-0.0089$, or **$-0.07\sigma$** of CMS's experimental uncertainty; $-0.23\sigma$ below `LP(KLP+cap) = 0.5775` and $-0.27\sigma$ below `ev(KLPh) = 0.5828`), while lying well above `q-only` (`0.2259`), `KLP(nocap)` (`0.3701`), and `LP(pos+cap)` (`0.4774`).
  - This small offset does **not** indicate any conflict with linear DGLAP or KLP unitarity for three quantitative reasons: (1) $-0.07\sigma$ is negligible compared to CMS's $\pm 0.122$ experimental error and omitted IA normalization uncertainty (under Kryshen's HERA IA baseline $278.4\;\mathrm{nb}$, CMS's $\sigma(\gamma\mathrm{Pb}\to\Upsilon\mathrm{Pb}) = 64.68 \pm 27.66\;\mathrm{nb}$ gives $\sqrt{\sigma/\sigma_{\mathrm{IA}}^{\mathrm{Kryshen}}} = 0.482 \pm 0.103$, still within $0.75\sigma$ of `0.5589`); (2) CMS defines $R_g^{\mathrm{Pb}} \equiv \sqrt{\sigma^{\mathrm{data}}/\sigma^{\mathrm{IA}}}$ at LO, whereas in full NLO $\overline{\mathrm{MS}}$ at $W = 217.92\;\mathrm{GeV}, \mu = m_b$, our evolved KLP-soft floor (`Rg(9.30e-4, 22.4) = 0.5589`) predicts **$\sqrt{R'R} = 0.5275$** (already *below* CMS's $0.55$, with KLP-hard at $0.5545$), because the NLO convolution shifts $\sqrt{R'R}$ downward by $\approx -0.031$ relative to $R_g^{\mathrm{Pb}}$ (plus $-2.5\%$ to $-3.3\%$ from Shuvaev GPD skewness); and (3) modest shifts in the conditional inputs ($-15\%$ or free-proton $x \ge 0.05$ gluon, or $-10\%$ quark singlet) lower `ev(KLPs)` itself to `0.5306`–`0.5391`, below $0.55$.
  - **Withdrawal of hybrid interval**: We do *not* combine any conditional lower floor with a 90% CL statistical fit upper limit into a single "combined physical bound"; conditional theoretical floors and 90% CL statistical posteriors (Section 4 below) are kept strictly separate.
- **Audit of global nPDF positivity/KLP violations at $Q_0^2 = 2.4\;\mathrm{GeV}^2$**: Over $x \in [10^{-5}, 10^{-2}]$, **45/200 (22.5%)** of `nNNPDF3.0` replicas have strictly negative nuclear gluons and **80/200 (40.0%)** fall below the KLP-soft curve, while `EPPS21`'s downward 90% CL Hessian ellipsoid minimizing $S_{\Upsilon}(|y|<1)$ enters $R_g^{\mathrm{Pb}}(10^{-3}, 2.4) < 0$ ($-0.0240$ at the quadratic minimum on $\|\vec w\|_2=1$; $-0.2176$ along the asymmetric 90% CL lower direction).

### 2. Multi-Family NLO Evaluation Against CMS PRL 2026 Coherent $\Upsilon(1S)$ (`arXiv:2604.05814`)
Using the NLO data-driven photoproduction ratio $R'(W)R(W)$ at $\mu_F = \mu_R = m_b = M_\Upsilon/2 = 4.73\;\mathrm{GeV}$ (with $\mu \in [m_b/2, 2m_b]$ scale band evaluated on central member 0, Woods–Saxon radius uncertainty $1.13\%$, Shuvaev GPD skewness factor $-3.53\%$ to $-6.63\%$, and a D'Agostini-free multiplicative log-normal $\pm 20\%$ correlated $\gamma p$ impulse-approximation baseline nuisance parameter $\ln\alpha \sim \mathcal{N}(0, 0.20^2)$ motivated by our finding that Kryshen's HERA IA baseline is $26.55\;\mu\mathrm{b}$ under Eskola's radius $R_{\mathrm{Pb}}=6.494\;\mathrm{fm}$ and $25.42\;\mu\mathrm{b}$ under De Vries $R_{\mathrm{Pb}}=6.624\;\mathrm{fm}$, exceeding CMS's implied IA baseline $21.32\;\mu\mathrm{b}$ in $|y|<1$ by factors of $1.245$ and $1.192$, and $278.4\;\mathrm{nb}$ vs. CMS's $213.8\;\mathrm{nb}$, ratio $1.302$, at $W=217.92\;\mathrm{GeV}$):

| Global nPDF set | $S_\Upsilon(\lvert y\rvert<1)$ ($\mu=m_b$, 90% CL) | Scale band $[\mu=2m_b,\,m_b/2]$ | $S_\Upsilon(1<\lvert y\rvert<2.4)$ (90% CL) | Pull vs. CMS $0.25 \pm 0.07$ | Log-normal $\pm 20\%$ IA pull (vs. CMS / vs. Kryshen IA) |
|---|---:|---:|---:|---:|---:|
| **TUJU21 (NNLO)** | $0.920^{+0.187}_{-0.147}$ | $[0.898,\,0.954]$ | $0.943^{+0.187}_{-0.149}$ | **$5.91\sigma$** | **$4.23\sigma$ / $5.10\sigma$** |
| **TUJU21 (NLO)** | $0.848^{+0.140}_{-0.116}$ | $[0.815,\,0.891]$ | $0.865^{+0.146}_{-0.125}$ | **$6.03\sigma$** | **$4.03\sigma$ / $4.93\sigma$** |
| **nCTEQ15HQ (NLO)** [19-pair asym.] | $0.730^{+0.171}_{-0.109}$ | $[0.688,\,0.817]$ | $0.737^{+0.198}_{-0.127}$ | **$4.97\sigma$** | **$3.45\sigma$ / $4.32\sigma$** |
| *(nCTEQ15HQ under LHAPDF `symm38`)* | *$0.730 \pm 0.256$* | *$[0.688,\,0.817]$* | — | *$2.81\sigma$* | *$2.59\sigma$ / —* |
| **nNNPDF3.0 (NLO)** | $0.479^{+0.114}_{-0.091}$ | $[0.442,\,0.576]$ | $0.509^{+0.098}_{-0.107}$ | **$2.75\sigma$** | **$2.01\sigma$ / $2.81\sigma$** |
| **EPPS21 (NLO)** | $0.518^{+0.165}_{-0.301}$ | $[0.465,\,0.610]$ | $0.525^{+0.164}_{-0.281}$ | $1.37\sigma$* | $1.31\sigma$* / $1.62\sigma$* |

- **Weak-shadowing global fits (`TUJU21 NLO/NNLO`) are excluded at $5.9\text{--}6.0\sigma$** under CMS's published uncertainty, remaining strongly disfavored at **$4.03\text{--}4.23\sigma$** under a D'Agostini-free log-normal $\pm 20\%$ multiplicative IA nuisance parameter (and **$4.93\text{--}5.10\sigma$** when consistently normalized to Kryshen/Eskola's HERA IA baseline $26.55\;\mu\mathrm{b}$, where $5.33/26.55 = 0.201$). `nCTEQ15HQ` is disfavored at $4.97\sigma$ ($3.45\sigma$ with log-normal $\pm 20\%$ IA; $4.32\sigma$ vs. Kryshen IA) under its 19-pair asymmetric Hessian ($2.81\sigma$ / $2.59\sigma$ under LHAPDF's `symm38` convention, which double-counts the 19 pairs because its `.info` header sets `ErrorType: symmHessian`, while 10 of the 19 opposite-quark pairs exhibit one-sided gluon shifts).
- **Experimental exclusivity-veto systematic (`arXiv:2604.19879`)**: As recently quantified by Dyndal and Harland-Lang (`arXiv:2604.19879`, April 2026), mid-rapidity hadrons from accompanying high-energy electromagnetic ion dissociation (EMD) can trigger experimental exclusivity vetoes, reducing $n^\gamma_{0nXn}$ by $20\text{--}25\%$ and $n^\gamma_{XnXn}$ by $45\text{--}50\%$ (lifting high-$W$ neutron-tagged $J/\psi$ cross sections by $\sim 2\times$) and introducing a subleading downward bias in inclusive `AnAn` UPC observables such as $\Upsilon(1S)$ that lies within our $\pm 20\%$ (and $30\%$ sensitivity-scan) correlated normalization systematic.
- **0 of 200 `nNNPDF3.0` replicas reach the CMS central value $0.25$**: the minimum across all 200 replicas is $0.3142$, rising to $0.3652$ (90% CL $[0.402, 0.585]$) among positive replicas and $0.3865$ ($[0.420, 0.590]$) among KLP-safe replicas.
- *Refining CMS PRL 2026's conclusion*: `EPPS21`'s apparent $1.3\sigma$ consistency relies on its unphysical negative-gluon / KLP-violating lower Hessian tail ($R_g^{\mathrm{Pb}}(10^{-3}, 2.4) = -0.2176$ at $S_{\Upsilon} = 0.2170$).

### 3. NLO Breakdown of the LO-IA $J/\psi$ Gluon Proxy & Scheme-Consistent $\Upsilon(1S)$ Evolution Benchmarks (No Linear vs. Nonlinear Discrimination)
- **Perturbative breakdown & small-$x$ insensitivity of NLO coherent $J/\psi$**: Across the 9 ALICE 2023 energies ($W = 19.12\text{--}813.05\;\mathrm{GeV}$), the NLO coherent $J/\psi$ amplitude suffers severe LO/NLO gluon cancellation: quarks carry **$65.0\%\text{--}74.1\%$** of the amplitude for $W \ge 97\;\mathrm{GeV}$ (vs. only **$11.4\%$** for $\Upsilon(1S)$ at $\mu = m_b$), the scale variation over $\mu \in [1.55, 3.10]\;\mathrm{GeV}$ spans a factor of **$2.79\times$** in $R'R$ at $W = 124.7\;\mathrm{GeV}$ (vs. $\pm 7\%$ on $\sqrt{R'R}$ for $\Upsilon(1S)$), and its $\mu$-slope flips sign between $W \le 31.5\;\mathrm{GeV}$ and $W \ge 97.1\;\mathrm{GeV}$. At $W = 24.55\text{--}31.53\;\mathrm{GeV}$ ($x = 9.7\times 10^{-3}\text{--}1.6\times 10^{-2}$), the NLO quark + antishadowing-gluon integral lifts `EPPS21` from LO $R_g(2.4) = 0.563\text{--}0.718$ to NLO $\sqrt{R'R}(\mu=2.39) = 0.994\text{--}1.045$, matching ALICE 2023 ($0.953\text{--}0.984$). Thus equating LO-IA $S_{\mathrm{Pb}}^{J/\psi}(x)$ with $\overline{\mathrm{MS}}$ NLO $R_g^{\mathrm{Pb}}(x, 2.4)$ introduces an artificial upward bias of $+0.25\text{ to }+0.45$ in $x \in [10^{-3}, 2\times 10^{-2}]$. Moreover, even when the initial small-$x$ $\overline{\mathrm{MS}}$ NLO gluon at $Q_0^2 = 2.4\;\mathrm{GeV}^2$ is lowered all the way to the conditional KLP-soft floor ($R_g = 0.2278$ at $x = 9.30 \times 10^{-4}$), full NLO $J/\psi$ still predicts $\sqrt{R'R}(W = 124.7\;\mathrm{GeV}) \in [0.6985, 0.7712]$ across $\mu \in [1.55, 3.10]\;\mathrm{GeV}$ (straddling ALICE 2023 $0.6427$ and ATLAS 2025 $0.755$, and compatible with the EMD-veto-corrected $J/\psi$ curve in `arXiv:2604.19879`). Because NLO $J/\psi$ is dominated by quarks and scale uncertainty, it cannot pin down the initial $\overline{\mathrm{MS}}$ NLO gluon tightly enough for a $J/\psi \to \Upsilon(1S)$ DGLAP evolution test. (Accordingly, we withdraw the earlier LO-IA $J/\psi \to \Upsilon$ evolution runs, which plugged biased LO-IA $J/\psi$ suppression values into NLO DGLAP.)
- **Scheme-consistent NLO $\Upsilon(1S)$ evolution benchmarks — no linear vs. nonlinear discrimination**: Evolving scheme-consistent $\overline{\mathrm{MS}}$ NLO initial conditions from $Q_0^2 = 2.4\;\mathrm{GeV}^2$ to $\mu \in \{m_b/2, m_b, 2m_b\}$ shows that **both linear NLO DGLAP and nonlinear NLO GLR–MQ can match CMS 2026 $\Upsilon(1S)$**:
  - *Linear NLO DGLAP from the conditional KLP-soft floor*: predicts $S_\Upsilon(|y|<1) = \mathbf{0.2782}$ at $\mu = m_b$ (scale band $[0.2299, 0.3306]$; pull $+0.40\sigma$ vs. CMS $0.25 \pm 0.07$, $0.32\sigma$ with $\pm 20\%$ log-normal IA; full NLO $\sqrt{R'R}(W=217.92) = 0.5275$); conditional KLP-hard yields $S_\Upsilon(|y|<1) = \mathbf{0.3074}$ ($[0.2583, 0.3584]$, pull $+0.82\sigma$ / $0.63\sigma$ with log-normal IA; $\sqrt{R'R} = 0.5545$). Linear NLO DGLAP is therefore **fully compatible** with CMS.
  - *Nonlinear NLO GLR–MQ recombination (`arXiv:2211.14094`) from the positivity- and KLP-safe `EPPS21` central initial condition*: lowers $S_\Upsilon(|y|<1)$ at $\mu = m_b$ from $0.5189$ (linear DGLAP) down to **$\mathbf{0.3969}$** ($r_0 = 1.25\;\mathrm{fm}$, scale band $[0.3269, 0.5461]$, pull $1.47\sigma$ with log-normal $\pm 20\%$ IA) and **$\mathbf{0.3736}$** ($r_0 = 1.12\;\mathrm{fm}$, $[0.3022, 0.5321]$, pull $1.26\sigma$ with log-normal IA).
  - **Conclusion**: No incompatibility with linear DGLAP and **no discrimination between linear DGLAP (with strong small-$x$ shadowing near the conditional KLP floor) and nonlinear GLR–MQ recombination (from a moderate initial condition)** is established by current coherent UPC data.

### 4. Updated 90% CL Posteriors on $R_g^A(x, Q^2)$ Across $(x, Q^2, A)$ (Clean NLO $\Upsilon(1S)$ Fit I), Width Decomposition & Audit of LO-IA / $T=1$ Pitfalls
Profiling/reweighting with the clean NLO CMS 2026 $\Upsilon(1S)$ dataset alone using the **D'Agostini-free $t_0$ covariance prescription** (`arXiv:0912.2276`, evaluating the $\pm 20\%$ correlated IA, $\pm 5\%$ photon-flux, and $3.3\%$ lumi/BR/efficiency multiplicative systematics on the set-specific prior theory prediction) is statistically healthy (`EPPS21` $P/T = 0.008$, $\chi^2: 4.60 \to 4.03$; `nNNPDF3.0` $N_{\mathrm{eff}} = 145.1/200$ [GK], $167.2/200$ [BF], $117.6/155$ [positive], $92.9/120$ [KLP-safe], $\chi^2: 4.33 \to 2.81$) and agrees within $\le 0.003$ in $R_g^{\mathrm{Pb}}$ with a direct profiled/marginalized log-normal IA nuisance calculation (`EPPS21` $0.741$ vs. $0.742$; `nNNPDF3.0 pos` $0.728$ vs. $0.731$). By contrast, evaluating multiplicative IA errors on the measured data (naive D'Agostini covariance) biases $R_g^{\mathrm{Pb}}$ further downward by $-0.012\text{ to }-0.015$ (`EPPS21` $0.730$; `nNNPDF3.0 pos` $0.716$, $N_{\mathrm{eff}} = 66.7$). Under primary D'Agostini-free Fit I (robust across $\mathrm{IA} \in [0\%, 30\%]$ and $\mu \in [m_b/2, 2m_b]$):

- **$^{208}\mathrm{Pb}$ at $x = 10^{-3}$ (90% CL statistical posteriors — separating positivity filtering from CMS data impact)**:
  - $Q^2 = 22.4\;\mathrm{GeV}^2$:
    - `EPPS21`: prior $0.752^{+0.094}_{-0.177} \to \mathbf{0.742^{+0.102}_{-0.172}}$ ($[0.571, 0.845]$; linear PZ: $0.743 \pm 0.104$, width $\times 0.97$).
    - `nNNPDF3.0` **three-stage 90% CL width decomposition**:
      - Raw prior (all 200 replicas): $0.749^{+0.069}_{-0.067}$ ($[0.682, 0.818]$), **90% width = $0.1355$ ($\approx 0.136$)**.
      - Positivity-filtered prior (155 replicas, *no CMS data*): $0.749^{+0.066}_{-0.046}$ ($[0.703, 0.815]$), **90% width = $0.1119$ ($\approx 0.112$, $-17.4\%$ reduction from positivity filtering alone)**.
      - Positivity-filtered + CMS $\Upsilon(1S)$ Fit I (GK): $\mathbf{0.731^{+0.048}_{-0.053}}$ ($[0.679, 0.779]$), **90% width = $0.1004$ ($\approx 0.100$)** — so the **CMS datum accounts for only a $10.3\%$ ($\approx 10\%$) reduction relative to the positivity-filtered prior** (while the combined $-25.9\%$ reduction relative to the raw prior is predominantly due to positivity filtering).
      - Unfiltered all 200 + CMS Fit I (GK): $\mathbf{0.728^{+0.051}_{-0.075}}$ ($[0.653, 0.779]$), width $0.1253$ (**$-7.5\%$** relative to the raw prior).
      - KLP-filtered prior (120 replicas, *no CMS data*): $0.750^{+0.065}_{-0.043}$, width $0.1087$ ($-19.8\%$ from KLP filtering alone) $\to$ KLP-filtered + CMS Fit I (GK): $\mathbf{0.736^{+0.043}_{-0.052}}$ ($[0.683, 0.779]$), width $0.0960$ (**$-11.7\%$** from the CMS datum relative to the KLP-filtered prior).
  - $Q^2 = 100.0\;\mathrm{GeV}^2$: `EPPS21` $\mathbf{0.804^{+0.074}_{-0.128}}$ ($[0.675, 0.878]$); `nNNPDF3.0` raw prior width $0.1010 \to$ pos-filtered prior $0.0858$ ($-15.0\%$ filter) $\to$ pos+CMS Fit I $\mathbf{0.800^{+0.037}_{-0.041}}$ ($[0.759, 0.837]$, width $0.0781$, **$-9.0\%$** data-driven reduction relative to the filtered prior; all+CMS $\mathbf{0.800^{+0.035}_{-0.054}}$, width $0.0895$, $-11.4\%$).
  - $Q^2 = 2.4\;\mathrm{GeV}^2, x = 10^{-3}$: `nNNPDF3.0` raw prior width $0.4695 \to$ pos-filtered prior $0.3920$ ($-16.5\%$ filter) $\to$ pos+CMS Fit I $0.3450$ ($-12.0\%$ data), whereas unfiltered all+CMS *widens* by $+9.1\%$ to $0.5121$ because CMS upweights negative-gluon replicas. At $x = 10^{-4}, Q^2 = 2.4\;\mathrm{GeV}^2$, unfiltered CMS reweighting pulls the 90% CL lower edge down to **$-1.487$**, whereas positivity/KLP filtering restores **$[+0.133, 0.491]$** (positive) / **$[+0.272, 0.502]$** (KLP-safe).
- **Correlated $A$-dependence at $x = 10^{-3}, Q^2 = 22.4\;\mathrm{GeV}^2$ (and $100\;\mathrm{GeV}^2$)**: While `EPPS21` ($0.742$) and positivity-filtered `nNNPDF3.0` ($0.731$) converge at $^{208}\mathrm{Pb}$, they diverge strongly at light nuclei: for $^{16}\mathrm{O}$, `EPPS21` propagates Pb suppression rigidly down to **$0.796^{+0.120}_{-0.224}$** ($0.842^{+0.092}_{-0.172}$ at $100\;\mathrm{GeV}^2$), whereas positivity-filtered `nNNPDF3.0` remains nearly unchanged from its pos-prior ($0.966 \pm 0.122 \to \mathbf{0.966^{+0.089}_{-0.116}}$; $0.972 \pm 0.100 \to 0.973^{+0.071}_{-0.107}$ at $100\;\mathrm{GeV}^2$), both above the conditional $^{16}\mathrm{O}$ `ev(KLPs)` floor $0.7354$ ($0.7739$ at $100\;\mathrm{GeV}^2$).
- **LO-IA $J/\psi$ scheme-mismatch & $T=1$ tolerance-omission audit (Fit II diagnostic)**: Attempting a naive joint LO-IA $J/\psi$ + NLO $\Upsilon(1S)$ fit (Fit II, 17 points, treating LO-IA $S_{\mathrm{Pb}}^{J/\psi}$ as $\overline{\mathrm{MS}}$ NLO $R_g^{\mathrm{Pb}}(x, 2.4)$) produces severe artificial tension (`EPPS21` total $\chi^2 = 326.4 \to 184.7$ for 17 points, i.e., $\chi^2/17 = 10.86$, $P/T = 1.241$; `nNNPDF3.0` total $\chi^2 = 42.1$, $\chi^2/17 = 2.47$, weight collapse $N_{\mathrm{eff}} = 1.2/200$), pulls $R_g^{\mathrm{Pb}}$ *upward* ($0.752 \to 0.812$ at $Q^2=22.4$; $0.388 \to 0.560$ at $Q^2=2.4$, further to $0.592$ if ALICE midrapidity is replaced by ATLAS 2025) as expected from the $+0.25$ to $+0.45$ LO-IA bias in Section 3, and omitting the Hessian tolerance ($T=1$ instead of $T=33$, as in `arXiv:2502.09063`) artificially shrinks the 90% CL width at $Q^2 = 2.4$ by an extra factor of **$2.4\times$** ($\times 0.17$ vs. $\times 0.42$).

---

## Claim

improvement of the published record

This work advances the published record on PC-211 by: (1) deriving conditional 2-loop $\overline{\mathrm{MS}}$ DGLAP + Woods–Saxon KLP and Convex-LP multi-nucleus lower bounds across $A = 12\text{--}208$ with full sensitivity audits (quark singlet, large-$x$ gluon matching, LP caps, KLP slope) and full NLO comparison with CMS's $R_g^{\mathrm{Pb}} = 0.55 \pm 0.12\;\text{(stat)} \pm 0.02\;\text{(syst)}$; (2) performing the first complete five-family NLO evaluation and D'Agostini-free, tolerance-aware profiling/reweighting of the April 2026 CMS coherent $\Upsilon(1S)$ measurement with full correlated systematics (excluding weak-shadowing `TUJU21 NLO/NNLO`, exposing the $19\text{--}25\%$ IA normalization discrepancy, auditing negative/KLP-violating tails in `EPPS21`/`nNNPDF3.0`, cleanly separating positivity-filtering narrowing from the $\sim 10\%$ CMS data-driven narrowing, and mapping the residual $A$-interpolation spread across $A = 12\text{--}208$); and (3) quantifying why LO-IA coherent $J/\psi$ fails as an $\overline{\mathrm{MS}}$ NLO gluon proxy across all 9 ALICE 2023 energies (and why $T=1$ reweighting over-narrows uncertainties by $2.4\times$). It is explicitly not a full solution: current coherent $\Upsilon(1S)$ and $J/\psi$ data do not yet discriminate between strong linear-DGLAP shadowing and nonlinear GLR–MQ recombination, and direct collider $p\mathrm{O}/\mathrm{OO}$ nPDF fits and future Electron–Ion Collider ($eA$ DIS) measurements remain necessary to resolve both light-nucleus $A$-dependence and small-$x$ nonlinear dynamics.

---

## Which open part

Physics Commons PC-211 (`partially_resolved`, kind: `numerical_bound`) asks for the small-$x$ nuclear-to-proton gluon ratio $R_g^A(x, Q)$ in a common factorization scheme ($\overline{\mathrm{MS}}$), its variation with $(x, Q, A)$, and quantitative bounds distinguishing gluon dynamics (leading-twist shadowing vs. nonlinear recombination/saturation). As documented in `arXiv:2602.15928` (§2), `arXiv:2604.05814`, and `arXiv:2610.13633`, four specific open gaps persisted as of late 2026:
1. **Unphysical negative/unitarity-violating small-$x$ lower tails** in official global nPDF fits (`EPPS21`, `nNNPDF3.0`) at $Q^2 \lesssim 4\;\mathrm{GeV}^2$ and the lack of 2-loop $\overline{\mathrm{MS}}$ DGLAP-evolved conditional unitarity lower bounds across $A = 12\text{--}208$.
2. **Absence of any multi-family NLO evaluation or D'Agostini-free global-fit assimilation of the April 2026 CMS coherent $\Upsilon(1S)$ measurement (`arXiv:2604.05814`)**, which probes $x \sim 10^{-3}$ at the highest coherent-UPC scale reached to date ($Q^2 = 22.4\;\mathrm{GeV}^2$).
3. **Unquantified perturbative reliability of LO-IA coherent $J/\psi$ extractions and reweighting (`arXiv:2502.09063`)** at NLO, and whether current coherent $J/\psi$ and $\Upsilon(1S)$ data can distinguish linear NLO DGLAP evolution from nonlinear GLR–MQ recombination.
4. **Quantification of how heavy-ion ($^{208}\mathrm{Pb}$) UPC constraints propagate (or fail to propagate) across $A \in \{12, 16, 56, 131, 197, 208\}$** under analytic vs. neural-network $A$-parametrizations.

Our work addresses (1) and (2) quantitatively, shows for (3) that LO-IA $J/\psi$ is severely biased at NLO and that current coherent UPC data do *not* discriminate linear DGLAP from nonlinear GLR–MQ, and maps the irreducible residual $A$-interpolation uncertainty in (4).

---

## Derivation

### 1. 2-Loop $\overline{\mathrm{MS}}$ Singlet DGLAP & Nonlinear GLR–MQ Evolution (`verify.py` Section 1)
We solve the coupled $\overline{\mathrm{MS}}$ singlet evolution equations for $\Omega(x, Q^2) = x\Sigma(x, Q^2)$ and $G(x, Q^2) = x g(x, Q^2)$ (per nucleon):
$$\frac{\partial}{\partial \ln Q^2}\begin{pmatrix}\Omega \\ G\end{pmatrix} = \left[\frac{\alpha_s(Q^2)}{2\pi} P^{(0)} + \left(\frac{\alpha_s(Q^2)}{2\pi}\right)^2 P^{(1)}\right] \otimes \begin{pmatrix}\Omega \\ G\end{pmatrix} - \delta_{\mathrm{GLR}}\frac{A\,\alpha_s^2(Q^2)}{R_A^2 Q^2}\begin{pmatrix}\frac{27}{160}\,G^2(x, Q^2) \\ \frac{81}{16}\int_x^1 \frac{dz}{z}\,G^2(z, Q^2)\end{pmatrix},$$
using the published Furmanski–Petronzio / Ellis–Stirling–Webber LO and NLO $\overline{\mathrm{MS}}$ singlet splitting functions $P_{ij}^{(0,1)}(z)$ in variable-flavor-number evolution across $m_b = 4.75\;\mathrm{GeV}$ and the Mueller–Qiu / Rausch–Guzey–Klasen (`arXiv:2211.14094`, Eq. 17) nonlinear recombination kernel with $R_A = r_0 A^{1/3}$ ($r_0 \in \{1.12, 1.25\}\;\mathrm{fm}$, taking consistent Pb/proton ratios with $A=1, R_p = r_0$ for the proton). Exact $N=2$ Mellin momentum conservation $\int_0^1 dz\,z\,[P_{qq}+P_{gq}] = \int_0^1 dz\,z\,[P_{qg}+P_{gg}] = 0$ is verified numerically to $\le 4.54 \times 10^{-13}$ at both $n_f=4$ and $n_f=5$. Discretizing the convolution on a 96-point logarithmic $x$-grid ($x \in [10^{-6}, 1]$) with 8-point Gauss–Legendre panel integration reproduces official LHAPDF6 `CT18ANLO` and `EPPS21` grids from $Q_0^2 = 2.4 \to 4.0, 22.4, 100.0\;\mathrm{GeV}^2$ to $0.02\%\text{--}0.43\%$ in $xg_p$ and $|\Delta R_g^{\mathrm{Pb}}| \le 0.0006$, and reproduces the `arXiv:2211.14094` $^{197}\mathrm{Au}$ GLR–MQ benchmark ($Q = 2 \to 10\;\mathrm{GeV}, x = 10^{-5}$: $-8.3\%$ quark, $-14.9\%$ gluon vs. published $9\text{--}15\%$, specifically $\sim 10\%$ quark and $14\text{--}15\%$ gluon).

### 2. Conditional Woods–Saxon KLP Geometric Unitarity & Convex-LP DGLAP Lower Bounds (`verify.py` Section 2)
For each nucleus $A \in \{12, 16, 56, 131, 197, 208\}$ with De Vries et al. 2pF/3pF Woods–Saxon density $\rho_A(r) = \rho_0[1+w(r/R)^2]/[1+\exp((r-R)/d)]$ normalized to $\int d^3r\,\rho_A = A$ and thickness $T_A(b) = \int_{-\infty}^\infty dz\,\rho_A(\sqrt{b^2+z^2})$, the KLP transverse-overlap unitarity model (`arXiv:0811.2210`, Eqs. 9–10) gives:
$$R_{g,\mathrm{unit}}^A(x, Q_0^2) = \frac{1}{A\,\sigma_N^{\mathrm{eff}}(x)}\int_0^\infty 2\pi b\,db\left\{1 - \left[1 - \frac{\sigma_N^{\mathrm{eff}}(x)}{A}T_A(b)\right]^A\right\}, \qquad \sigma_N^{\mathrm{eff}}(x) = \pi(\hbar c)^2\big[4 B_0 + 8\alpha'\ln(1/x)\big],$$
evaluated for both the conservative soft-Pomeron slope ($B_0 = 4.0\;\mathrm{GeV}^{-2}, \alpha' = 0.25\;\mathrm{GeV}^{-2}$) and the HERA exclusive $J/\psi$ hard slope ($B_0 = 4.15\;\mathrm{GeV}^{-2}, \alpha' = 0.116\;\mathrm{GeV}^{-2}$, `arXiv:2404.17476`, Eq. 11). Because `EPPS21` does not distribute a native $^{131}\mathrm{Xe}$ LHAPDF6 grid, its $^{131}\mathrm{Xe}$ initial singlet/gluon baseline in Section 2 is constructed on the same `CT18A`/`EPPS21` foundation by linear interpolation in $A^{1/3}$ between $^{56}\mathrm{Fe}$ and $^{197}\mathrm{Au}$ (while native `nNNPDF3.0` $^{131}\mathrm{Xe}$ grids are used directly in Section 7).

Computing the $2n \times 2n$ linear NLO DGLAP propagator $U(Q^2 \leftarrow Q_0^2)$ via 4th-order Runge–Kutta verifies numerically that $\min_{x \le 10^{-2}, z} U_{gq}(x, z) = 0$ and $\min_{x \le 10^{-2}, z} U_{gg}(x, z) = 0$ (non-negative gluon-production rows). At the evolution grid node closest to $10^{-3}$, namely $x = 9.30 \times 10^{-4}$ (index 47 of the 96-point log-grid; spline-interpolated $x = 1.00 \times 10^{-3}$ cross-checked explicitly), we obtain nested **conditional** lower bounds:
- `q-only`: sets $G_A \equiv 0$, depending on the `EPPS21` central quark singlet $\Omega_A(z, 2.4)$, `CT18ANLO` proton baseline, and linear 2-loop DGLAP.
- `KLP(nocap)`: sets $G_A(z) = R_{g,\mathrm{unit}}^A(z) G_p(z)$ for $z < 0.05$ and $G_A(z) = 0$ for $z \ge 0.05$, additionally depending on the KLP model and soft slope.
- `LP(pos+cap)` and `LP(KLP+cap)`: minimize $R_g^A(x, Q^2)$ over all initial gluons carrying the `EPPS21` central gluon momentum fraction $M_{g,A}(Q_0^2) = \int_0^1 G_A(z, Q_0^2)\,dz$ subject to $L(z) \le G_A(z) \le U_{\mathrm{cap}}(z)$ via `scipy.optimize.linprog(method="highs")`:
$$\min_{G_A} \frac{U_{gg}(x,\cdot)\cdot G_A + U_{gq}(x,\cdot)\cdot \Omega_A}{G_p(x, Q^2)} \quad \text{s.t.}\quad L(z) \le G_A(z) \le U_{\mathrm{cap}}(z),\quad \sum_j w_j^{\mathrm{trap}} G_A(z_j) = M_{g,A}(Q_0^2),$$
with $L(z) = 0$ for `LP(pos+cap)` and $L(z) = R_{g,\mathrm{unit}}^A(z) G_p(z)$ ($z < 0.05$) for `LP(KLP+cap)`, and nominal large-$x$ upper caps $1.20\,G_p$ ($z<0.05$), $1.35\,G_p$ ($0.05 \le z < 0.25$), $1.50\,G_p$ ($z \ge 0.25$) explicitly audited against relaxed caps `1.35/1.50/2.00`, `1.50/2.00/3.00`, and uncapped.
- `ev(KLPs)` and `ev(KLPh)`: evolve $G_A(z, Q_0^2) = R_{g,\mathrm{unit}}^A(z) G_p(z)$ for $z < 0.05$ matched to the `EPPS21` central nuclear gluon $G_A^{\mathrm{EPPS21}}(z, Q_0^2)$ for $z \ge 0.05$, explicitly audited against $\pm 15\%$ scaling and free-proton replacement of the $z \ge 0.05$ gluon as well as a $-10\%$ shift in $\Omega_A$.

### 3. NLO Exclusive Photoproduction Kernel & Data-Driven UPC Observables (`verify.py` Sections 3–5)
We implement the Ivanov–Schäfer–Szymanowski–Krasnikov (`hep-ph/0401131`, Erratum 2015) NLO gluon and quark-singlet hard-scattering amplitudes $\mathcal{I}_g(\xi, \mu_F, \mu_R)$ and $\mathcal{I}_q(\xi, \mu_F)$ in the forward-GPD limit ($H_g(x, \xi) = xg(x), H_q^S(x, \xi) = \sum_{q=u,d,s,c}[q(x)+\bar q(x)]$, matching `arXiv:2203.11613` and `arXiv:2303.03007`), with $y = (x-\xi)/(2\xi)$ and $\xi = M_V^2/(2W^2 - M_V^2)$:
$$\mathcal{I}_g = \int_{-1/2}^{y_{\max}} \frac{dy}{y(1+y)}\left[\alpha_s(\mu_R) + \frac{\alpha_s^2(\mu_R)}{4\pi}f_g(y)\right] F^g(\xi(1+2y)), \qquad \mathcal{I}_q = \frac{\alpha_s^2(\mu_R) C_F}{\pi}\int_{-1/2}^{y_{\max}} \frac{dy}{1+2y}f_q(y)\, x\Sigma(\xi(1+2y)).$$
To eliminate float64 catastrophic cancellation among the $O(1/y^2)$ terms in $f_g(y)$ near the $Q\bar Q$ Coulomb threshold $y \to 0$ (where $f_g(y) \sim c_{-1}/\sqrt{-y} + \text{logs}$), we separate the closed-form $\ln^2(-y)$ and $\ln(-y)$ coefficients and extract the holomorphic Puiseux expansion of $t\cdot f_{g,\mathrm{rem}}(-t^2)$ ($t = \sqrt{-y}$) via 64-point Cauchy FFT on $|t| = 0.32$ for $|y| < 0.06$, deforming the constant $F(\xi)$ piece onto the upper semicircle $y = \delta e^{i\theta}$ ($\theta: \pi \to 0$) and subtracting $F(\xi)$ along $[-\delta, +\delta]$. Contour $\delta$-independence between $\delta = 0.02$ and $0.08$ holds to $2.17 \times 10^{-6}$ on smooth test functions and $3.47 \times 10^{-5}$ on the embedded `CT18ANLO` spline.

Following Eskola et al. (`arXiv:2303.03007`, Eqs. 17–20), the rapidity-binned coherent nuclear suppression factor is computed via the data-driven NLO ratio:
$$S_V(\Delta y) = \frac{\int_{\Delta y} dy \sum_{\pm} \left[k_\pm \frac{dN_\gamma^{\mathrm{Pb}}}{dk_\pm}\right] \sigma_{\mathrm{IA}}(\gamma\mathrm{Pb}\to V\mathrm{Pb}; W_\pm)\,\frac{|\mathcal{I}_g^{\mathrm{Pb}}(W_\pm) + \mathcal{I}_q^{\mathrm{Pb}}(W_\pm)|^2}{|\mathcal{I}_g^{p}(W_\pm) + \mathcal{I}_q^{p}(W_\pm)|^2}}{\int_{\Delta y} dy \sum_{\pm} \left[k_\pm \frac{dN_\gamma^{\mathrm{Pb}}}{dk_\pm}\right] \sigma_{\mathrm{IA}}(\gamma\mathrm{Pb}\to V\mathrm{Pb}; W_\pm)},$$
with Glauber-convolved Weizsäcker–Williams photon flux $k\,dN_\gamma^{\mathrm{Pb}}/dk$ ($\sigma_{NN} = 90\;\mathrm{mb}$), Woods–Saxon form-factor integral $\int_{|t_{\min}|}^{0.35} dt\,|F_{\mathrm{Pb}}(-t)|^2$ (evaluated at Eskola's radius $R_{\mathrm{Pb}} = 1.12 A^{1/3} - 0.86 A^{-1/3} = 6.494\;\mathrm{fm}$ and cross-checked against De Vries $6.624 \pm 0.035\;\mathrm{fm}$), and Kryshen's HERA $\gamma p \to \Upsilon p$ parametrization (`arXiv:2303.03007`, Eq. 18). This reproduces `arXiv:2303.03007` **Fig. 7** (data-driven forward-nPDF curves) at $y=0$ to $\sim 1.5\%$ ($16.97, 14.48, 12.91\;\mu\mathrm{b}$ for $\mu = m_b/2, m_b, 2m_b$ vs. $\sim 17.2, 14.7, 13.1\;\mu\mathrm{b}$). GPD skewness corrections are audited explicitly via the Shuvaev ratio $[R_g(\lambda_{\mathrm{Pb}})/R_g(\lambda_p)]^2$ with $R_g(\lambda) = 2^{2\lambda+3}\Gamma(\lambda+5/2)/[\sqrt{\pi}\,\Gamma(\lambda+4)]$, giving modest $-3.53\%$ to $-6.63\%$ downward shifts across all four families.

In Section 5, rather than evolving biased LO-IA $J/\psi$ suppression values as initial $\overline{\mathrm{MS}}$ NLO gluons, we evolve only scheme-consistent $\overline{\mathrm{MS}}$ NLO initial distributions (`Zero gluon (x<0.05)`, conditional `KLP soft`/`KLP hard` floors, and `EPPS21` central) from $Q_0^2 = 2.4\;\mathrm{GeV}^2$ to $\mu \in \{m_b/2, m_b, 2m_b\}$ under linear 2-loop DGLAP and nonlinear NLO GLR–MQ ($r_0 = 1.25, 1.12\;\mathrm{fm}$), evaluating both $S_\Upsilon(\Delta y)$ and the midrapidity amplitude ratio $\sqrt{R'R}(W = 217.92\;\mathrm{GeV}, \mu = m_b)$ directly.

### 4. D'Agostini-Free Tolerance-Aware Hessian Profiling & Bayesian Reweighting (`verify.py` Sections 6–7)
For Hessian sets (`EPPS21` $N_{\mathrm{eig}}=24, T=33$; `nCTEQ15HQ` $N_{\mathrm{eig}}=19$ true pairs, $T=35$; `TUJU21 NLO/NNLO` $N_{\mathrm{eig}}=16, T=50$), we implement both the linear and nonlinear quadratic Paukkunen–Zurita equations (`arXiv:1402.6623`, §3):
$$\chi^2_{\mathrm{new}}(\vec w) = T \sum_{k=1}^{N_{\mathrm{eig}}} w_k^2 + \big(\vec y(\vec w) - \vec y_{\mathrm{exp}}\big)^T C^{-1}\big(\vec y(\vec w) - \vec y_{\mathrm{exp}}\big), \qquad y_i(\vec w) = y_i[S_0] + \sum_k \big(D_{ik}^{(1)} w_k + D_{ik}^{(2)} w_k^2\big),$$
monitoring the compatibility penalty $P = T\|\vec w^{\min}\|_2^2$ and propagating rotated 90% CL eigenvectors $\delta\vec w^{(k)} = \pm \hat v^{(k)}\sqrt{T/\hat\epsilon_k}$ coherently to every nucleus $A \in \{12, 16, 56, 131, 197, 208\}$. For `nNNPDF3.0` ($N_{\mathrm{rep}} = 200$ correlated Pb+$p$ replicas, pairing nuclear replica $k$ with proton replica $k$), we compute both Giele–Keller ($\omega_k \propto e^{-\chi_k^2/2}$) and Ball–Forte ($\omega_k \propto (\chi_k^2)^{(N_{\mathrm{dat}}-1)/2} e^{-\chi_k^2/2}$) weights, effective sample size $N_{\mathrm{eff}} = \exp(-\sum_k p_k \ln p_k)$, midpoint-CDF 90% CL quantiles, and **separate** unfiltered priors, positivity-filtered priors ($155/200$ replicas with $R_g^{\mathrm{Pb}}(x, 2.4) \ge 0$), KLP-filtered priors ($120/200$ replicas), and their respective CMS-reweighted posteriors so that filtering-driven narrowing and data-driven narrowing are never conflated.

To avoid D'Agostini downward bias (`arXiv:0912.2276`) when fitting multiplicative normalization systematics to strongly suppressed data ($S_\Upsilon = 0.25 \ll S_{\mathrm{th}}$), our primary Fit I covariance matrix evaluates all multiplicative correlated systematics on `CMS 2026` $\Upsilon(1S)$—luminosity/BR/efficiency ($3.3\%$), photon flux ($5\%$), and $\gamma p$ IA baseline ($\pm 20\%$, audited at $0\%$ and $30\%$)—using the set-specific prior theory vector $y_{t_0}$, cross-checked explicitly against direct marginalized/profiled log-normal IA nuisance likelihoods ($\ln\alpha \sim \mathcal{N}(0, 0.20^2)$). Experimental covariance matrices for the Fit II diagnostic include the published $6\times 6$ `CMS 2023` total covariance (Jacobian-propagated to $R_g^{\mathrm{Pb}}$ plus residual IA), the full 5-source `ALICE 2023` correlation structure, and a $10\%$ correlated NLO/skewness systematic on LO-IA $J/\psi$ points (`arXiv:2305.19060`, §6.3).

---

## Verification

`verify.py` is 100% self-contained (Python 3 stdlib + `numpy` + `scipy` only; zero network calls; zero external file I/O; raw published LHAPDF6 knots packed as pure JSON + `float32` binary with SHA-256 provenance hashes and zero `pickle`, plus verbatim HEPData tables). Executed offline from `/tmp` (`python3 -W error verify.py`), it reproduces every number in `SOLUTION.md` and `CHANGES.md` and passes all assertions with zero warnings in **~6.1 seconds** with exit code `0`:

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

[2] CONDITIONAL KLP UNITARITY & NLO-DGLAP / CONVEX-LP LOWER BOUNDS (x = 9.30e-4, A = 12..208)
  Conditionality: evaluated at grid node x=9.30e-04, Q0^2=2.4 GeV^2, linear 2-loop MS-bar DGLAP,
  CT18ANLO proton baseline, EPPS21 central quark singlet (Xe131 A^(1/3)-interpolated), Woods-Saxon
  KLP model & slope (soft alpha'=0.25 / hard alpha'=0.116 GeV^-2), assumed large-x upper caps (LP),
  and EPPS21 central gluon at x >= 0.05 (evolved KLP values).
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
  x>=0.05 gluon sensitivity of ev(KLPs) (Pb208, x=9.30e-4, Q^2=22.4): EPPS21=0.5589 | 0.85*EPPS21=0.5306 | 1.15*EPPS21=0.5873 | free-p G_p=0.5391 | zero=0.3701
  x-grid check for Pb208 ev(KLPs) (Q^2=22.4): x=9.30e-4 -> 0.5589 | interp x=1.00e-3 -> 0.5602 | x_LO(W=217.9)=1.88e-3 -> 0.5722
  CMS PRL 2026 Table 2 comparison: R_g^Pb = 0.55 ± 0.12 (stat) ± 0.02 (syst) [tot ±0.122] lies -0.0089 (-0.07σ) just below conditional ev(KLPs)=0.5589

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
  Coherent J/psi exact NLO sqrt(R'R) for conditional KLP-soft floor vs ALICE 2023:
  W [GeV] | ALICE23 | KLP mu=1.55 | KLP mu=2.00 | KLP mu=2.39 | KLP mu=3.10
    19.12 |  0.9322 |      0.7580 |      0.5555 |      0.4594 |      0.3706
    24.55 |  0.9843 |      0.8448 |      0.6669 |      0.5746 |      0.4621
    31.53 |  0.9534 |      0.8892 |      0.7642 |      0.7020 |      0.5963
    97.11 |  0.6741 |      0.7695 |      0.7427 |      0.7683 |      0.8111
   124.69 |  0.6427 |      0.7417 |      0.6985 |      0.7257 |      0.7712
   160.10 |  0.5915 |      0.7303 |      0.6647 |      0.6896 |      0.7330
   493.14 |  0.5040 |      0.7424 |      0.5903 |      0.6007 |      0.6278
   633.21 |  0.4656 |      0.7467 |      0.5833 |      0.5901 |      0.6134
   813.05 |  0.4674 |      0.7498 |      0.5740 |      0.5786 |      0.5993
  Coherent Upsilon(1S) exact NLO at W=217.92 GeV (EPPS21):
    mu=m_b/2 (2.37 GeV): R'R=0.6093 (sqrt=0.7806), q-share=13.6%
    mu=m_b   (4.73 GeV): R'R=0.5199 (sqrt=0.7210), q-share=11.4%
    mu=2m_b  (9.46 GeV): R'R=0.4633 (sqrt=0.6807), q-share=22.6%

[4] ALL FIVE GLOBAL nPDF FAMILIES VS CMS PRL 2026 COHERENT Upsilon(1S) + SYSTEMATICS
  IA Baseline Discrepancy (|y|<1): Kryshen(R=6.494)=26.55 ub / DeVries(6.624)=25.42 ub vs CMS implied=21.32 ub (ratios=1.245/1.192)
  IA Baseline Discrepancy (W=217.92 GeV): Kryshen=278.4 nb vs CMS implied=213.8 nb (ratio=1.302)
  Eskola (2303.03007) Fig. 7 data-driven y=0 benchmark: m_b/2=16.97, m_b=14.48, 2m_b=12.91 ub (ref: ~17.2, ~14.7, ~13.1)
  CMS Table 2 R_g^Pb rescaled to Kryshen IA (278.4 nb): 0.482 ± 0.103 (vs CMS published 0.55 ± 0.12)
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

[5] SCHEME-CONSISTENT NLO Upsilon(1S) EVOLUTION BENCHMARK (LINEAR DGLAP VS NONLINEAR GLR-MQ; NO DISCRIMINATION)
  Note: LO-IA J/psi initial-condition evolution runs are withdrawn (LO-IA J/psi is biased upward by +0.25..+0.45 at NLO).
  --- Scale mu = m_b/2 (2.37 GeV) ---
    Zero gluon (x<0.05) + DGLAP     : S_bin1=0.1865, S_bin2=0.2043
    KLP soft floor      + DGLAP     : S_bin1=0.3306, S_bin2=0.3524
    KLP hard floor      + DGLAP     : S_bin1=0.3584, S_bin2=0.3803
    EPPS21 central      + DGLAP     : S_bin1=0.6109, S_bin2=0.6246
    EPPS21 central      + GLR(1.25) : S_bin1=0.5461, S_bin2=0.5606
    EPPS21 central      + GLR(1.12) : S_bin1=0.5321, S_bin2=0.5466
  --- Scale mu = m_b (4.73 GeV) ---
    Zero gluon (x<0.05) + DGLAP     : S_bin1=0.1410, S_bin2=0.1354
    KLP soft floor      + DGLAP     : S_bin1=0.2782, S_bin2=0.2770
    KLP hard floor      + DGLAP     : S_bin1=0.3074, S_bin2=0.3061
    EPPS21 central      + DGLAP     : S_bin1=0.5189, S_bin2=0.5260
    EPPS21 central      + GLR(1.25) : S_bin1=0.3969, S_bin2=0.4093
    EPPS21 central      + GLR(1.12) : S_bin1=0.3736, S_bin2=0.3865
  --- Scale mu = 2m_b (9.46 GeV) ---
    Zero gluon (x<0.05) + DGLAP     : S_bin1=0.0997, S_bin2=0.1083
    KLP soft floor      + DGLAP     : S_bin1=0.2299, S_bin2=0.2447
    KLP hard floor      + DGLAP     : S_bin1=0.2583, S_bin2=0.2726
    EPPS21 central      + DGLAP     : S_bin1=0.4618, S_bin2=0.5086
    EPPS21 central      + GLR(1.25) : S_bin1=0.3269, S_bin2=0.3815
    EPPS21 central      + GLR(1.12) : S_bin1=0.3022, S_bin2=0.3577
  Comparison with CMS PRL 2026 at mu = m_b (demonstrating NO linear vs nonlinear discrimination):
    KLP soft floor      + DGLAP     : S_bin1=0.2782 (pull=+0.40σ, logN 20% IA=0.32σ) | W=217.92 NLO sqrt(R'R)=0.5275 vs Rg(9.30e-4)=0.5589
    KLP hard floor      + DGLAP     : S_bin1=0.3074 (pull=+0.82σ, logN 20% IA=0.63σ) | W=217.92 NLO sqrt(R'R)=0.5545 vs Rg(9.30e-4)=0.5827
    EPPS21 central      + GLR(1.25) : S_bin1=0.3969 (pull=+2.10σ, logN 20% IA=1.47σ) | W=217.92 NLO sqrt(R'R)=0.6307 vs Rg(9.30e-4)=0.6790
    EPPS21 central      + GLR(1.12) : S_bin1=0.3736 (pull=+1.77σ, logN 20% IA=1.26σ) | W=217.92 NLO sqrt(R'R)=0.6119 vs Rg(9.30e-4)=0.6634

[6] EXACT PAUKKUNEN-ZURITA PROFILING & nNNPDF3.0 REWEIGHTING (FIT I, FIT II, T=1 BUG)
  --- FIT I: Clean Exact-NLO CMS 2026 Upsilon(1S) ONLY (D'Agostini-free t0 cov, ±20% IA, ±5% flux) ---
    EPPS21 (T=33)   : chi2  4.60-> 4.03 (P/T=0.008) | Rg(1e-3,22.4): 0.752+0.094-0.177 -> 0.742+0.102-0.172
    nCTEQ15HQ (T=35): chi2  8.48-> 8.38 (P/T=0.001) | Rg(1e-3,22.4): 0.880+0.097-0.065 -> 0.878+0.094-0.065
    TUJU21 NLO(T=50): chi2 10.14-> 9.96 (P/T=0.002) | Rg(1e-3,22.4): 0.929+0.066-0.058 -> 0.927+0.069-0.053
    TUJU21 NNLO(50) : chi2 11.00->10.71 (P/T=0.003) | Rg(1e-3,22.4): 0.963+0.080-0.067 -> 0.959+0.079-0.066
    nNNPDF3.0 (GK all): chi2  4.33-> 2.81 (Neff=145.1/200) | Rg(1e-3,22.4): 0.749+0.069-0.067 -> 0.728+0.051-0.075
    nNNPDF3.0 (BF all): chi2      -> 3.17 (Neff=167.2/200) | -> 0.733+0.048-0.060
    nNNPDF3.0 (GK pos): chi2      -> 3.01 (Neff=117.6/155) | pos-prior 0.749+0.066-0.046 -> 0.731+0.048-0.053
    nNNPDF3.0 (GK KLP): chi2      -> 3.34 (Neff= 92.9/120) | KLP-prior 0.750+0.065-0.043 -> 0.736+0.043-0.052
    nNNPDF3.0 90% CL width decomposition at Pb208, x=1e-3 (filtering vs. CMS data):
      Q^2=  2.4: raw=0.4695 -> pos-prior=0.3920 (-16.5% filter) -> pos+CMS=0.3450 (-12.0% data; -26.5% combined) | all+CMS=0.5121 (+9.1% data) | KLP-prior=0.2965 -> KLP+CMS=0.2692 (-9.2% data)
      Q^2= 22.4: raw=0.1355 -> pos-prior=0.1119 (-17.4% filter) -> pos+CMS=0.1004 (-10.3% data; -25.9% combined) | all+CMS=0.1253 (-7.5% data) | KLP-prior=0.1087 -> KLP+CMS=0.0960 (-11.7% data)
      Q^2=100.0: raw=0.1010 -> pos-prior=0.0858 (-15.0% filter) -> pos+CMS=0.0781 (-9.0% data; -22.7% combined) | all+CMS=0.0895 (-11.4% data) | KLP-prior=0.0835 -> KLP+CMS=0.0825 (-1.2% data)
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
    EPPS21 Fit II (T=33): chi2(17 pts) 326.4->184.7 (chi2/17=10.86), P/T=1.241 | ATLAS-mid P/T=1.221
    nNNPDF3.0 Fit II    : chi2(17 pts) -> 42.1 (chi2/17=2.47), Neff=1.2/200 (SEVERE WEIGHT COLLAPSE!)
    Rg(1e-3, 2.4): Prior=0.388+0.288-0.610 | FitII(T=33)=0.560+0.124-0.250 (x0.42) | ATLAS=0.592 | Buggy(T=1)=0.605+0.034-0.122 (x0.17)
    Rg(1e-3,22.4): FitII(T=33)=0.812+0.047-0.099 vs Buggy(T=1)=0.796+0.029-0.056

[7] CORRELATED A-DEPENDENCE PROPAGATION (CLEAN FIT I, A = 12..208) & 90% CL POSTERIORS
  --- x = 1e-3, Q^2 = 22.4 GeV^2 (90% CL) ---
  Nuc   | EPPS21 prior -> FitI            | nNNPDF3.0 raw -> FitI (all)     | nNNPDF3.0 pos-prior -> pos+FitI    
  C12   | 0.808±0.172 -> 0.801+0.124-0.228 | 0.986±0.092 -> 0.987+0.063-0.090 | 0.978±0.100 -> 0.979+0.069-0.098   
  O16   | 0.804±0.168 -> 0.796+0.120-0.224 | 0.978±0.120 -> 0.978+0.080-0.111 | 0.966±0.122 -> 0.966+0.089-0.116   
  Fe56  | 0.781±0.146 -> 0.773+0.103-0.197 | 0.930±0.219 -> 0.923+0.224-0.190 | 0.918±0.204 -> 0.918+0.176-0.190   
  Xe131 | (not in EPPS21)                 | 0.852±0.217 -> 0.840+0.270-0.230 | 0.853±0.202 -> 0.845+0.236-0.184   
  Au197 | 0.754±0.135 -> 0.744+0.101-0.171 | 0.773±0.077 -> 0.748+0.089-0.085 | 0.772±0.072 -> 0.749+0.065-0.084   
  Pb208 | 0.752±0.136 -> 0.742+0.102-0.172 | 0.749±0.068 -> 0.728+0.051-0.075 | 0.749±0.056 -> 0.731+0.048-0.053   
  --- x = 1e-3, Q^2 = 100.0 GeV^2 (90% CL) ---
  Nuc   | EPPS21 prior -> FitI            | nNNPDF3.0 raw -> FitI (all)     | nNNPDF3.0 pos-prior -> pos+FitI    
  C12   | 0.851±0.132 -> 0.846+0.095-0.176 | 0.989±0.078 -> 0.989+0.053-0.079 | 0.982±0.082 -> 0.983+0.051-0.090   
  O16   | 0.848±0.129 -> 0.842+0.092-0.172 | 0.984±0.098 -> 0.978+0.074-0.093 | 0.972±0.100 -> 0.973+0.071-0.107   
  Fe56  | 0.831±0.111 -> 0.825+0.077-0.150 | 0.947±0.179 -> 0.943+0.180-0.170 | 0.930±0.174 -> 0.930+0.147-0.164   
  Xe131 | (not in EPPS21)                 | 0.884±0.178 -> 0.874+0.211-0.178 | 0.882±0.161 -> 0.881+0.190-0.145   
  Au197 | 0.812±0.099 -> 0.804+0.073-0.128 | 0.829±0.061 -> 0.811+0.067-0.064 | 0.828±0.050 -> 0.813+0.047-0.066   
  Pb208 | 0.811±0.099 -> 0.804+0.074-0.128 | 0.815±0.051 -> 0.800+0.035-0.054 | 0.814±0.043 -> 0.800+0.037-0.041   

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
ALL ASSERTIONS PASSED SUCCESSFULLY in 6.06 seconds (exit 0).
==========================================================================
```

---

## Sources

Every source listed below was directly opened and verified during this revision:

1. M. A. C. Lamont, *"Measuring the gluon distribution in nuclei at an Electron-Ion Collider,"* PANIC 2014 / DESY-PROC-2014-04/44 (2014), pp. 242–245. DOI: `10.3204/DESY-PROC-2014-04/44`, URL: `https://www-library.desy.de/preparch/desy/proc/proc14-04/44.pdf`
2. F. Jonas, C. Loizides, A. Mazeliauskas, P. Paakkinen, N. Strangmann, *"A compendium of cold-nuclear matter baseline predictions in light-ion collisions,"* Eur. Phys. J. C (2026), §2. arXiv: `2602.15928`, URL: `https://arxiv.org/abs/2602.15928`
3. DOE/NSF Nuclear Science Advisory Committee, *A New Era of Discovery: The 2023 Long Range Plan for Nuclear Science* (2023), §3.4.1.4, pp. 42–43. URL: `https://nuclearsciencefuture.org/wp-content/uploads/2024/03/23-G06476-2024-LRP-8.5x11-pcg-v1.5-3.14.24.pdf`
4. CMS Collaboration, *"Observation of nuclear suppression in coherent $\Upsilon(1S)$ photoproduction off heavy nuclei at the LHC,"* Phys. Rev. Lett. (2026). DOI: `10.1103/ll3f-l5xv`, arXiv: `2604.05814`, URL: `https://arxiv.org/abs/2604.05814`; HEPData record DOI: `10.17182/hepdata.165283`, URL: `https://www.hepdata.net/record/165283`
5. CMS Collaboration, *"Probing Small Bjorken-$x$ Nuclear Gluonic Structure via Coherent $J/\psi$ Photoproduction in Ultraperipheral Pb-Pb Collisions at $\sqrt{s_{\mathrm{NN}}} = 5.02\;\mathrm{TeV}$,"* Phys. Rev. Lett. 131 (2023) 262301. arXiv: `2303.16984`, URL: `https://arxiv.org/abs/2303.16984`; HEPData record DOI: `10.17182/hepdata.138867`, URL: `https://www.hepdata.net/record/138867`
6. ALICE Collaboration, *"Energy dependence of coherent photonuclear production of $J/\psi$ mesons in ultra-peripheral Pb-Pb collisions at $\sqrt{s_{\mathrm{NN}}} = 5.02\;\mathrm{TeV}$,"* JHEP 10 (2023) 119. arXiv: `2305.19060`, URL: `https://arxiv.org/abs/2305.19060`; HEPData record: `https://www.hepdata.net/record/ins2666011`
7. ATLAS Collaboration, *"Measurement of coherent exclusive $J/\psi \to \mu^+\mu^-$ production in ultraperipheral Pb+Pb collisions at $\sqrt{s_{\mathrm{NN}}} = 5.36\;\mathrm{TeV}$ with the ATLAS detector,"* (2025). arXiv: `2509.04135`, URL: `https://arxiv.org/abs/2509.04135`; HEPData record: `https://www.hepdata.net/record/ins2966819`
8. K. J. Eskola, P. Paakkinen, H. Paukkunen, C. A. Salgado, *"EPPS21: A global QCD analysis of nuclear PDFs,"* Eur. Phys. J. C 82 (2022) 413. arXiv: `2112.12462`, URL: `https://arxiv.org/abs/2112.12462`
9. R. Abdul Khalek, R. Gauld, T. Giani, E. R. Nocera, T. R. Rabemananjara, J. Rojo, *"nNNPDF3.0: evidence for a modified partonic structure in heavy nuclei,"* Eur. Phys. J. C 82 (2022) 507. arXiv: `2201.12363`, URL: `https://arxiv.org/abs/2201.12363`
10. P. Duwentäster, T. Ježo, M. Klasen, K. Kovařík, A. Kusina, K. F. Muzakka, F. I. Olness, R. Ruiz, I. Schienbein, J. Y. Yu, *"Impact of heavy quark and quarkonium data on nuclear gluon PDFs,"* Phys. Rev. D 105 (2022) 114043 (`nCTEQ15HQ`). arXiv: `2204.09982`, URL: `https://arxiv.org/abs/2204.09982`
11. I. Helenius, M. Walt, W. Vogelsang, *"NNLO nuclear parton distribution functions with electroweak-boson production data from the LHC,"* Phys. Rev. D 105 (2022) 094031 (arXiv: `2112.11904`, URL: `https://arxiv.org/abs/2112.11904`) & DIS2022 proceedings *"TUJU21: nuclear PDFs with electroweak-boson data at NNLO"* (arXiv: `2207.04654`, URL: `https://arxiv.org/abs/2207.04654`)
12. nCTEQ Collaboration (K. Greve, T. Ježo, A. Kusina, J. Wissmann, M. Klasen, F. I. Olness et al.), *"nCTEQ26 nuclear parton distribution functions,"* (Oct 2026). arXiv: `2610.13633`, URL: `https://arxiv.org/abs/2610.13633`
13. D. Yu. Ivanov, A. Schäfer, L. Szymanowski, G. Krasnikov, *"Exclusive photoproduction of a heavy vector meson in QCD,"* Eur. Phys. J. C 34 (2004) 297 & Erratum Eur. Phys. J. C 75 (2015) 75. arXiv: `hep-ph/0401131`, URL: `https://arxiv.org/abs/hep-ph/0401131`
14. K. J. Eskola, C. A. Flett, V. Guzey, T. Löytäinen, H. Paukkunen, *"Exclusive $J/\psi$ photoproduction in ultraperipheral Pb+Pb collisions at the LHC to next-to-leading order perturbative QCD,"* Phys. Rev. C 106 (2022) 035202 (arXiv: `2203.11613`, URL: `https://arxiv.org/abs/2203.11613`) and *"Predictions for exclusive $\Upsilon$ photoproduction in ultraperipheral $\mathrm{Pb}+\mathrm{Pb}$ collisions at the LHC at next-to-leading order in perturbative QCD,"* Eur. Phys. J. C 83 (2023) 758 (arXiv: `2303.03007`, URL: `https://arxiv.org/abs/2303.03007`)
15. B. Z. Kopeliovich, E. Levin, I. K. Potashnikova, I. Schmidt, *"Unitarity bound for gluon shadowing,"* Phys. Rev. C 79 (2009) 044904. arXiv: `0811.2210`, URL: `https://arxiv.org/abs/0811.2210`
16. J. Rausch, V. Guzey, M. Klasen, *"Numerical evaluation of the nonlinear GLR-MQ evolution equations for nuclear parton distribution functions,"* Phys. Rev. D 107 (2023) 054003. arXiv: `2211.14094`, URL: `https://arxiv.org/abs/2211.14094`
17. H. Paukkunen, P. Zurita, *"PDF reweighting in the Hessian matrix approach,"* JHEP 12 (2014) 100. arXiv: `1402.6623`, URL: `https://arxiv.org/abs/1402.6623`
18. R. D. Ball, L. Del Debbio, S. Forte, A. Guffanti, J. I. Latorre, J. Rojo, M. Ubiali (NNPDF Collaboration), *"Fitting Parton Distribution Data with Multiplicative Normalization Uncertainties,"* JHEP 05 (2010) 075. arXiv: `0912.2276`, URL: `https://arxiv.org/abs/0912.2276`
19. V. Guzey, M. Strikman, *"Nuclear suppression of coherent $J/\psi$ photoproduction in heavy-ion UPCs and leading twist nuclear shadowing,"* Phys. Rev. C 110 (2024) 045201. arXiv: `2404.17476`, URL: `https://arxiv.org/abs/2404.17476`
20. P. Lu, Z. Tang, X. Wu, W. Zha, *"Probing Gluon Shadowing in Heavy Nuclei through Bayesian Reweighting of $J/\psi$ Photoproduction in Ultra-Peripheral Collisions,"* (Feb 2025). arXiv: `2502.09063`, URL: `https://arxiv.org/abs/2502.09063`
21. M. Dyndal, L. A. Harland-Lang, *"A First Account of the Impact of Ion Electromagnetic Dissociation on Event Exclusivity in Ultraperipheral LHC Collisions,"* (April 2026). arXiv: `2604.19879`, URL: `https://arxiv.org/abs/2604.19879`

---

## Comparison with known results

### 1. Earlier GitHub Submissions (`OpenRSI-Foundation/physics-commons`)
Searching `OpenRSI-Foundation/physics-commons` on 2026-12-29 for `"[PC-211]"` in issue titles returned only our own open submission **Issue #11536** (which this submission revises to address all three reviewer points); no other PC-211 submissions exist.

### 2. Quantitative Comparison with the Best Published Results

| Topic / Published Benchmark | Best Published Result (published values) | What Is Genuinely New Here |
|---|---|---|
| **Global nPDF bounds on $R_g^{\mathrm{Pb}}(10^{-3}, Q^2)$ (90% CL)** | `EPPS21` (`2112.12462`): $0.388^{+0.288}_{-0.610}$ ($2.4$), $0.752^{+0.094}_{-0.177}$ ($22.4$), $0.811^{+0.069}_{-0.129}$ ($100$); `nNNPDF3.0` (`2201.12363`): $0.411\,[0.134, 0.603]$ ($2.4$, negative at $x \le 10^{-4}$), $0.749^{+0.069}_{-0.067}$ ($22.4$, width $0.1355$), $0.815 \pm 0.051$ ($100$); `nCTEQ15HQ` (`2204.09982`): $0.880^{+0.097}_{-0.065}$ ($22.4$); `TUJU21 NLO/NNLO` (`2112.11904`/`2207.04654`): $0.929$/$0.963$ ($22.4$); `nCTEQ26` (`2610.13633`): agrees within uncertainties with `EPPS21`/`nNNPDF3.0` at $Q=2\;\mathrm{GeV}$ (slightly higher central value, tighter heavy-flavor gluon band; explicitly omits AA/UPC data). | First D'Agostini-free assimilation of **CMS PRL 2026 coherent $\Upsilon(1S)$ (`2604.05814`)** via full NLO amplitudes: shifts `EPPS21` to $0.742^{+0.102}_{-0.172}$ ($22.4$) / $0.804^{+0.074}_{-0.128}$ ($100$) and `nNNPDF3.0` to $0.728^{+0.051}_{-0.075}$ (all, width $0.1253$, $-7.5\%$) and **$0.731^{+0.048}_{-0.053}$** (positivity-filtered, width $0.1004$: **$-17.4\%$ from positivity filtering alone [$0.1355 \to 0.1119$] and $-10.3\%$ from the CMS datum [$0.1119 \to 0.1004$]**) at $22.4\;\mathrm{GeV}^2$, and **$0.800^{+0.037}_{-0.041}$** at $100\;\mathrm{GeV}^2$ ($-15.0\%$ filter, $-9.0\%$ data); **excludes `TUJU21 NLO/NNLO` at $5.9\text{--}6.0\sigma$** ($4.03\text{--}4.23\sigma$ under a log-normal $\pm 20\%$ multiplicative IA nuisance parameter vs. CMS IA; $4.93\text{--}5.10\sigma$ vs. Kryshen IA) and disfavors `nCTEQ15HQ` at $4.97\sigma$ ($3.45\sigma$ log-normal IA, 19-pair asymmetric Hessian). |
| **Conditional unitarity lower bounds on $R_g^A(x, Q^2)$ & CMS $R_g^{\mathrm{Pb}}$** | Kopeliovich et al. (`0811.2210`, Eqs. 9–10): geometric bound at fixed low scale $Q_0^2 = 1.69\;\mathrm{GeV}^2$, compared only to obsolete EPS08; CMS (`2604.05814`, Table 2): LO-IA extraction $R_g^{\mathrm{Pb}}(x\approx 10^{-3}, \mu^2 = 22.4\;\mathrm{GeV}^2) = 0.55 \pm 0.12\;\text{(stat)} \pm 0.02\;\text{(syst)}$ (excluding IA baseline uncertainty). | Establishes non-negativity of the 2-loop $\overline{\mathrm{MS}}$ gluon evolution kernel rows $U_{gq}, U_{gg} \ge 0$ ($x \le 10^{-2}$), deriving **conditional Woods–Saxon KLP + NLO DGLAP and Convex-LP lower bounds** at $x = 9.30 \times 10^{-4}$ across all 6 nuclei $A = 12\text{--}208$ with full dependence audits (for $^{208}\mathrm{Pb}$ at $22.4\;\mathrm{GeV}^2$: $0.2259$ quark-only, $0.3701$ uncapped KLP, $0.5775$ LP with nominal caps, $0.5589$ evolved KLP-soft; for $^{16}\mathrm{O}$: $0.5555$ uncapped / $0.7354$ evolved KLP-soft). Shows CMS's $0.55 \pm 0.12$ lies just below ($-0.07\sigma$) conditional `ev(KLPs) = 0.5589`, while full NLO $\sqrt{R'R}(W=217.92) = 0.5275$ for `ev(KLPs)` lies *below* $0.55$, confirming full consistency. Exposes that 45/200 (80/200) `nNNPDF3.0` replicas violate positivity (KLP-soft) at $2.4\;\mathrm{GeV}^2$. |
| **CMS PRL 2026 $\Upsilon(1S)$ (`2604.05814`) & Eskola et al. (`2303.03007`)** | `2303.03007` (Fig. 7) computed data-driven NLO $\Upsilon(1S)$ predictions for `EPPS21` prior to data; CMS (`2604.05814`) compared visually only to `EPPS21`/`EPS09`, concluding NLO pQCD is consistent within large nPDF uncertainties, and omitted IA baseline uncertainty from $S_\Upsilon = 0.25 \pm 0.07$ and $R_g^{\mathrm{Pb}} = 0.55 \pm 0.12$. | Extends full NLO evaluation to **all five global sets**, identifies a **$19\text{--}25\%$ IA normalization discrepancy** between Kryshen's HERA baseline ($26.55\;\mu\mathrm{b}$ at $R=6.494\;\mathrm{fm}$ / $25.42\;\mu\mathrm{b}$ at $R=6.624\;\mathrm{fm}$) and CMS's implied baseline ($21.32\;\mu\mathrm{b}$, and $278.4$ vs. $213.8\;\mathrm{nb}$ at $W=217.92\;\mathrm{GeV}$), accounts for EMD hadron-veto systematics (`2604.19879`), and **refines CMS's conclusion**: `EPPS21` reaches $S_\Upsilon = 0.25$ *only* in its unphysical negative-gluon tail ($R_g(10^{-3}, 2.4) = -0.2176$), while 0/200 `nNNPDF3.0` replicas reach $0.25$ (min positive $0.3652$). |
| **Coherent $J/\psi$ LO-IA reweighting (`2502.09063`) & NLO evolution (`2211.14094`, `2404.17476`)** | Lu–Tang–Wu–Zha (`2502.09063`) reweighted `EPPS21`/`nCTEQ15` with Run 1–2 LO-IA $J/\psi$ using unscaled $T=1$ replica weights ($R_g^{\mathrm{Pb}}(10^{-4}, 2.4) \approx 0.60$); Rausch–Guzey–Klasen (`2211.14094`) computed NLO GLR–MQ on $^{197}\mathrm{Au}$ without testing against CMS 2026 $\Upsilon(1S)$. | Demonstrates quantitatively across all 9 `ALICE 2023` energies why LO-IA $J/\psi$ breaks down as an $\overline{\mathrm{MS}}$ NLO gluon proxy ($65\text{--}74\%$ quark share, $2.79\times$ scale swing, $+0.25\text{--}0.45$ upward bias in $x \in [10^{-3}, 2\times 10^{-2}]$, and $\sqrt{R'R}(124.7\;\mathrm{GeV}) \in [0.699, 0.771]$ even at the KLP-soft floor), exposes the **$2.4\times$ artificial width collapse** from omitting $T=33$ in `2502.09063`, and benchmarks scheme-consistent linear NLO DGLAP (`KLP-soft`: $S_\Upsilon = 0.2782$) vs. nonlinear NLO GLR–MQ (`EPPS21`: $0.3969 / 0.3736$) against CMS 2026, establishing clearly that **current data do not exclude linear DGLAP and do not discriminate linear from nonlinear evolution**. |
| **Light-ion $A$-dependence (`2602.15928`)** | Jonas et al. (`2602.15928`, §2) catalogued prior $A$-interpolation differences at $Q^2=100\;\mathrm{GeV}^2$ (`EPPS21` $^{16}\mathrm{O}$: $0.848$, `nNNPDF3.0`: $0.984$) without UPC constraints or unitarity bounds. | Propagates CMS 2026 NLO $\Upsilon(1S)$ constraints coherently across $A = 12\text{--}208$: demonstrates that Pb UPC data tightens $^{208}\mathrm{Pb}$ into agreement (`EPPS21` $0.742$, `nNNPDF3.0` pos $0.731$ at $22.4\;\mathrm{GeV}^2$) while leaving $^{16}\mathrm{O}$ separated by $0.17$ (`EPPS21` $0.796^{+0.120}_{-0.224}$ vs. `nNNPDF3.0` pos $0.966^{+0.089}_{-0.116}$, both above the conditional $^{16}\mathrm{O}$ `ev(KLPs)` floor $0.7354$), quantifying the residual $A$-interpolation uncertainty awaiting LHC $p\mathrm{O}$/OO nPDF fits and the EIC. |
