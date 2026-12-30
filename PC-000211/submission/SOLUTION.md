# [PC-211] Solution: NLO constraints on the nuclear gluon ratio R_g^A for x in 1e-5 to 1e-2 from conditional unitarity, global nPDF sets and CMS Upsilon(1S) data

## Result

We establish $\overline{\text{MS}}$ NLO constraints on $R_g^A(x,Q^2)=g_A/[Ag_p]$ ($x\in[10^{-5},10^{-2}]$, $Q^2\in[2.4,100]\,\text{GeV}^2$, $A=12\text{–}208$) via 2-loop DGLAP/GLR–MQ, conditional KLP/LP bounds, five nPDFs, and CMS $\Upsilon(1S)$ (`2604.05814`).

**1. Conditional Lower Bounds ($x=9.30\times10^{-4}$) & CMS Check.** With $U_{gq},U_{gg}\ge0$ ($x\le10^{-2}$), **conditional** bounds at $x=9.30\times10^{-4}$ depend on linear DGLAP ($Q_0^2=2.4\,\text{GeV}^2$), CT18ANLO, EPPS21 quark singlet, KLP slope ($\alpha'=0.25/0.116$), LP caps (1.20/1.35/1.50), and EPPS21 $g_A(x\ge0.05)$ (`Derivation §2`):
- Pb208 (22.4 GeV²): q-only 0.2259, KLP(nocap) 0.3701, LP(pos/KLP+cap) 0.4774/0.5775, ev(KLPs/h) **0.5589/0.5828** (100 GeV²: **0.6204/0.6404**); O16 ev(KLPs) **0.7354/0.7739**.
- CMS $R_g^{\text{Pb}}=0.55\pm0.12\pm0.02$ lies $-0.07\sigma$ below ev(KLPs)=0.5589; NLO $\sqrt{R'R}(217.9\,\text{GeV},m_b)=0.5275<0.55$ (consistent; hybrid bound withdrawn). At 2.4 GeV², 45/200 nNNPDF3.0 replicas are negative (80/200 `<KLP`); EPPS21 90% tail hits $-0.2176$.

**2. Five-Family NLO Evaluation vs. CMS $\Upsilon(1S)$ (`2604.05814`).** Baseline $|y|<1$ cross-section ratios $S_\Upsilon=\text{Data}/\text{IA}$ use the **forward-GPD limit** ($\mu=m_b=4.73\,\text{GeV}$; Shuvaev skewness **not** applied, matching `2303.03007` Fig. 7 & Fit I). Pulls include log-normal ±20% IA error (CMS omits IA error; Kryshen 26.55 vs. CMS 21.32 μb); Shuvaev $[\tilde R_g(\lambda_{\text{Pb}})/\tilde R_g(\lambda_p)]^2$ ($\tilde R_g=2^{-\lambda}R_g$, within $\le0.5\%$ of exact NLO `nGPD/nPDF`) on right:

| nPDF set | Fwd-GPD $S_\Upsilon$ | **IA pull (CMS/Kr)** | Shuvaev → $S_\Upsilon$, pull |
|---|---:|---:|---:|
| **TUJU21 (NNLO)** | 0.920 +0.187/-0.147 | **4.23σ / 5.10σ** | 0.9911 → 0.912, 4.20σ |
| **TUJU21 (NLO)** | 0.848 +0.140/-0.116 | **4.03σ / 4.93σ** | 0.9912 → 0.841, 4.00σ |
| **nCTEQ15HQ** [19p] | 0.730 +0.171/-0.109 | **3.45σ / 4.32σ** | 0.9924 → 0.724, 3.43σ |
| *(nCTEQ15HQ sym38)* | *0.730 ± 0.256* | *2.59σ / —* | *0.724, 2.58σ* |
| **nNNPDF3.0** | 0.479 +0.114/-0.091 | **2.01σ / 2.81σ** | 0.9852 → 0.472, 1.96σ |
| **EPPS21** | 0.518 +0.165/-0.301 | 1.31σ* / 1.62σ* | 0.9891 → 0.513, 1.29σ* |

TUJU21 NLO/NNLO are strongly disfavored at **4.03–4.23σ** (**4.00–4.20σ** skewed; exact NLO **4.01–4.21σ**; 4.93–5.10σ vs. Kryshen IA; 5.91–6.03σ ignoring IA). 0/200 nNNPDF3.0 replicas hit 0.25 (min pos 0.3652); *EPPS21 hits 0.25 only in its negative tail.

**3. NLO $J/\psi$ Breakdown & $\Upsilon(1S)$ Evolution (No Discrimination).** Across 9 ALICE energies, NLO $J/\psi$ is quark-dominated (65–74%, 2.79× scale swing, +0.25–0.45 LO-IA bias). Scheme-consistent $\Upsilon(1S)$ matches CMS under DGLAP (KLP-soft: 0.2782, IA pull 0.32σ) & GLR–MQ (EPPS21: 0.3969/0.3736, 1.47/1.26σ): **no linear vs. nonlinear discrimination**.

**4. Fit I Posteriors, Width Decomposition & $A$-Dependence.** Fit I ($t_0$ cov, ±20% IA) at Pb208 ($10^{-3}$, 22.4 GeV², 90% CL): EPPS21 0.742 +0.102/-0.172; nNNPDF3.0 width 0.1355 → pos-prior 0.1119 (**-17.4% filter**) → pos+CMS 0.731 +0.048/-0.053 (0.1004, **-10.3% CMS**; all+CMS 0.728, -7.5%). O16 stays split (EPPS21 0.796 vs. nNNPDF3.0 0.966). Fit II: LO-IA $J/\psi$ fails ($P/T=1.241$, $N_{\text{eff}}=1.2$); $T=1$ over-narrows 2.4×.

---

## Claim

improvement of the published record

## Which open part

PC-211 (`partially_resolved`, `numerical_bound`) asks for $\overline{\mathrm{MS}}$ $R_g^A(x,Q)$, its $(x,Q,A)$ dependence, and bounds on gluon dynamics (shadowing vs. nonlinear recombination). Per `2602.15928` (§2), `2604.05814`, and `2610.13633`, four gaps persisted:
1. **Negative/unitarity-violating tails** in global nPDFs (`EPPS21`, `nNNPDF3.0`) at $Q^2\lesssim 4\,\text{GeV}^2$ and lack of 2-loop $\overline{\mathrm{MS}}$ DGLAP conditional unitarity lower bounds across $A=12\text{--}208$.
2. **No five-family NLO evaluation or D'Agostini-free assimilation of CMS 2026 coherent $\Upsilon(1S)$ (`2604.05814`)** with IA baseline uncertainty and Shuvaev skewness checks at $Q^2=22.4\,\text{GeV}^2$.
3. **Unquantified NLO reliability of LO-IA coherent $J/\psi$ reweighting (`2502.09063`)**, and whether current UPC data separate linear DGLAP from nonlinear GLR–MQ evolution.
4. **Propagation of $^{208}\text{Pb}$ UPC constraints across $A\in\{12,16,56,131,197,208\}$** under analytic vs. neural-network $A$-parametrizations.

We resolve (1)–(2) quantitatively, show for (3) that LO-IA $J/\psi$ is severely biased at NLO and current UPC data do *not* separate linear from nonlinear evolution, and quantify the $A$-spread in (4). Explicitly not a full solution: $p\text{O}/\text{OO}$ fits and EIC $eA$ DIS remain needed for light-ion $A$-dependence and small-$x$ nonlinearity.

---

## Derivation

*Scope of record improvement*: This work advances PC-211 through (1) conditional 2-loop $\overline{\mathrm{MS}}$ DGLAP + Woods–Saxon KLP and Convex-LP multi-nucleus lower bounds across $A=12\text{--}208$ with full sensitivity audits and NLO comparison to CMS's $R_g^{\mathrm{Pb}}$; (2) the first complete five-family NLO evaluation and D'Agostini-free, tolerance-aware profiling/reweighting of CMS 2026 coherent $\Upsilon(1S)$ (`arXiv:2604.05814`) with correlated IA uncertainty and exact Shuvaev GPD skewness checks (explicitly separating positivity-filtering narrowing [$-17.4\%$] from CMS data-driven narrowing [$-10.3\%$]); and (3) a full 9-energy NLO diagnostic of LO-IA coherent $J/\psi$ (`arXiv:2303.16984`, `arXiv:2305.19060`, `arXiv:2509.04135`, `arXiv:2502.09063`) together with scheme-consistent $\Upsilon(1S)$ evolution showing no linear-vs.-nonlinear discrimination yet.

### 1. 2-Loop $\overline{\mathrm{MS}}$ Singlet DGLAP & Nonlinear GLR–MQ Evolution (`verify.py` Section `[1]`)
We solve the coupled $\overline{\mathrm{MS}}$ singlet evolution equations for $\Omega(x, Q^2) = x\Sigma(x, Q^2)$ and $G(x, Q^2) = x g(x, Q^2)$ (per nucleon):
$$\frac{\partial}{\partial \ln Q^2}\begin{pmatrix}\Omega \\ G\end{pmatrix} = \left[\frac{\alpha_s(Q^2)}{2\pi} P^{(0)} + \left(\frac{\alpha_s(Q^2)}{2\pi}\right)^2 P^{(1)}\right] \otimes \begin{pmatrix}\Omega \\ G\end{pmatrix} - \delta_{\mathrm{GLR}}\frac{A\,\alpha_s^2(Q^2)}{R_A^2 Q^2}\begin{pmatrix}\frac{27}{160}\,G^2(x, Q^2) \\ \frac{81}{16}\int_x^1 \frac{dz}{z}\,G^2(z, Q^2)\end{pmatrix},$$
using the published Furmanski–Petronzio / Ellis–Stirling–Webber LO and NLO $\overline{\mathrm{MS}}$ singlet splitting functions $P_{ij}^{(0,1)}(z)$ in variable-flavor-number evolution across $m_b = 4.75\;\mathrm{GeV}$ and the Mueller–Qiu / Rausch–Guzey–Klasen (`arXiv:2211.14094`, Eq. 17) nonlinear recombination kernel with $R_A = r_0 A^{1/3}$ ($r_0 \in \{1.12, 1.25\}\;\mathrm{fm}$, taking consistent Pb/proton ratios with $A=1, R_p = r_0$ for the proton). Exact $N=2$ Mellin momentum conservation $\int_0^1 dz\,z\,[P_{qq}+P_{gq}] = \int_0^1 dz\,z\,[P_{qg}+P_{gg}] = 0$ is verified numerically to $\le 4.54 \times 10^{-13}$ at both $n_f=4$ and $n_f=5$. Discretizing the convolution on a 96-point logarithmic $x$-grid ($x \in [10^{-6}, 1]$) with 8-point Gauss–Legendre panel integration reproduces official LHAPDF6 `CT18ANLO` and `EPPS21` grids from $Q_0^2 = 2.4 \to 4.0, 22.4, 100.0\;\mathrm{GeV}^2$ to $0.02\%\text{--}0.43\%$ in $xg_p$ and $|\Delta R_g^{\mathrm{Pb}}| \le 0.0006$, and reproduces the `arXiv:2211.14094` $^{197}\mathrm{Au}$ GLR–MQ benchmark ($Q = 2 \to 10\;\mathrm{GeV}, x = 10^{-5}$: $-8.3\%$ quark, $-14.9\%$ gluon vs. published $\sim 10\%$ quark and $14\text{--}15\%$ gluon).

### 2. Conditional Woods–Saxon KLP Geometric Unitarity & Convex-LP DGLAP Lower Bounds (`verify.py` Section `[2]`)
For each nucleus $A \in \{12, 16, 56, 131, 197, 208\}$ with De Vries et al. 2pF/3pF Woods–Saxon density $\rho_A(r) = \rho_0[1+w(r/R)^2]/[1+\exp((r-R)/d)]$ normalized to $\int d^3r\,\rho_A = A$ and thickness $T_A(b) = \int_{-\infty}^\infty dz\,\rho_A(\sqrt{b^2+z^2})$, the KLP transverse-overlap unitarity model (`arXiv:0811.2210`, Eqs. 9–10) gives:
$$R_{g,\mathrm{unit}}^A(x, Q_0^2) = \frac{1}{A\,\sigma_N^{\mathrm{eff}}(x)}\int_0^\infty 2\pi b\,db\left\{1 - \left[1 - \frac{\sigma_N^{\mathrm{eff}}(x)}{A}T_A(b)\right]^A\right\}, \qquad \sigma_N^{\mathrm{eff}}(x) = \pi(\hbar c)^2\big[4 B_0 + 8\alpha'\ln(1/x)\big],$$
evaluated for both the conservative soft-Pomeron slope ($B_0 = 4.0\;\mathrm{GeV}^{-2}, \alpha' = 0.25\;\mathrm{GeV}^{-2}$) and the HERA exclusive $J/\psi$ hard slope ($B_0 = 4.15\;\mathrm{GeV}^{-2}, \alpha' = 0.116\;\mathrm{GeV}^{-2}$, `arXiv:2404.17476`, Eq. 11). Because `EPPS21` does not distribute a native $^{131}\mathrm{Xe}$ LHAPDF6 grid, its $^{131}\mathrm{Xe}$ initial singlet/gluon baseline in Section `[2]` is constructed on the same `CT18A`/`EPPS21` foundation by linear interpolation in $A^{1/3}$ between $^{56}\mathrm{Fe}$ and $^{197}\mathrm{Au}$ (while native `nNNPDF3.0` $^{131}\mathrm{Xe}$ grids are used directly in Section `[7]`).

Computing the $2n \times 2n$ linear NLO DGLAP propagator $U(Q^2 \leftarrow Q_0^2)$ via 4th-order Runge–Kutta verifies numerically that $\min_{x \le 10^{-2}, z} U_{gq}(x, z) = 0$ and $\min_{x \le 10^{-2}, z} U_{gg}(x, z) = 0$ (non-negative gluon-production rows). Every entry in the multi-nucleus table below is **conditional**, evaluated at the evolution grid node **$x = 9.30 \times 10^{-4}$** (index 47 of the 96-point log-grid), and depends explicitly on:
- `q-only`: sets $G_A \equiv 0$, depending on linear 2-loop $\overline{\mathrm{MS}}$ DGLAP from $Q_0^2 = 2.4\;\mathrm{GeV}^2$, gluon positivity ($G_A \ge 0$), `CT18ANLO` proton baseline, and `EPPS21` central nuclear quark singlet $\Omega_A(z, 2.4\;\mathrm{GeV}^2)$.
- `KLP(nocap)`: sets $G_A(z) = R_{g,\mathrm{unit}}^A(z) G_p(z)$ for $z < 0.05$ and $G_A(z) = 0$ for $z \ge 0.05$, additionally depending on the Woods–Saxon KLP model and soft-Pomeron slope.
- `LP(pos+cap)` and `LP(KLP+cap)`: minimize $R_g^A(x, Q^2)$ over all initial gluons carrying the `EPPS21` central gluon momentum fraction $M_{g,A}(Q_0^2) = \int_0^1 G_A(z, Q_0^2)\,dz$ subject to $L(z) \le G_A(z) \le U_{\mathrm{cap}}(z)$ via `scipy.optimize.linprog(method="highs")`:
$$\min_{G_A} \frac{U_{gg}(x,\cdot)\cdot G_A + U_{gq}(x,\cdot)\cdot \Omega_A}{G_p(x, Q^2)} \quad \text{s.t.}\quad L(z) \le G_A(z) \le U_{\mathrm{cap}}(z),\quad \sum_j w_j^{\mathrm{trap}} G_A(z_j) = M_{g,A}(Q_0^2),$$
with $L(z) = 0$ for `LP(pos+cap)` and $L(z) = R_{g,\mathrm{unit}}^A(z) G_p(z)$ ($z < 0.05$) for `LP(KLP+cap)`, and nominal large-$x$ upper caps $1.20\,G_p$ ($z<0.05$), $1.35\,G_p$ ($0.05 \le z < 0.25$), $1.50\,G_p$ ($z \ge 0.25$).
- `ev(KLPs)` and `ev(KLPh)`: evolve $G_A(z, Q_0^2) = R_{g,\mathrm{unit}}^A(z) G_p(z)$ for $z < 0.05$ matched to the `EPPS21` central nuclear gluon $G_A^{\mathrm{EPPS21}}(z, Q_0^2)$ for $z \ge 0.05$.

| Nucleus ($A$) | $Q^2\;[\mathrm{GeV}^2]$ | KLP soft ($2.4$) | KLP hard ($2.4$) | Cond. `q-only` ($g_A\equiv 0$) | Cond. `KLP(nocap)` ($g_A(z\ge 0.05)\equiv 0$) | Cond. `LP(pos+cap)` | Cond. `LP(KLP+cap)` | Cond. `ev(KLPs)` | Cond. `ev(KLPh)` |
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

**Explicit sensitivity audits ($^{208}\mathrm{Pb}$, $x = 9.30 \times 10^{-4}, Q^2 = 22.4\;\mathrm{GeV}^2$) & CMS Table 2 comparison**:
- *Large-$x$ LP caps*: relaxing nominal `1.20/1.35/1.50` (`pos=0.4774 / KLP=0.5775`) to `1.35/1.50/2.00` (`0.4281 / 0.5401`), `1.50/2.00/3.00` (`0.3735 / 0.4969`), or uncapped (`0.2259 / 0.3701`).
- *$x \ge 0.05$ gluon matching in `ev(KLPs)`*: scaling `EPPS21` central $G_{\mathrm{Pb}}(x \ge 0.05)$ by $0.85$ / $1.15$ shifts `ev(KLPs)` from `0.5589` to `0.5306` / `0.5873` ($\pm 0.0283$); free-proton $G_p(x \ge 0.05)$ gives `0.5391`; zero gives `KLP(nocap) = 0.3701`.
- *Initial quark singlet*: a $-10\%$ shift in $\Omega_{\mathrm{Pb}}(z, 2.4)$ lowers `q-only` from `0.2259` to `0.2033` and `ev(KLPs)` from `0.5589` to `0.5363`.
- *Evaluation node $x$*: spline-interpolating `ev(KLPs)` from $x = 9.30 \times 10^{-4}$ (`0.5589`) to $x = 1.00 \times 10^{-3}$ gives `0.5602`, and to CMS's LO $x_{\mathrm{LO}} = M_\Upsilon^2/W^2 = 1.88 \times 10^{-3}$ gives `0.5722`.
- *Comparison with CMS `arXiv:2604.05814` Table 2*: CMS extracts $R_g^{\mathrm{Pb}}(x \approx 10^{-3}, \mu^2 = 22.4\;\mathrm{GeV}^2) = 0.55 \pm 0.12\;\text{(stat)} \pm 0.02\;\text{(syst)}$ ($\pm 0.122$ experimental, omitting IA baseline uncertainty). Its central value $0.55$ lies $-0.0089$ ($-0.07\sigma$) just below conditional `ev(KLPs) = 0.5589` ($-0.23\sigma$ below `LP(KLP+cap) = 0.5775`, $-0.27\sigma$ below `ev(KLPh) = 0.5828`) and well above `q-only`, `KLP(nocap)`, and `LP(pos+cap)`. Under Kryshen's HERA IA baseline (`278.4 nb` vs. CMS implied `213.8 nb`), CMS's $\sigma(\gamma\mathrm{Pb}\to\Upsilon\mathrm{Pb}) = 64.68 \pm 27.66\;\mathrm{nb}$ rescales to $0.482 \pm 0.103$ ($-0.75\sigma$ below `0.5589`). Crucially, CMS defines $R_g^{\mathrm{Pb}} \equiv \sqrt{\sigma^{\mathrm{data}}/\sigma^{\mathrm{IA}}}$ at LO, whereas in exact NLO $\overline{\mathrm{MS}}$ at $W = 217.92\;\mathrm{GeV}, \mu = m_b$, `ev(KLPs)` predicts $\sqrt{R'R} = 0.5275$ (already *below* CMS's $0.55$; `ev(KLPh)` gives $0.5545$). Conditional theoretical floors and 90% CL statistical fit posteriors are kept strictly separate (no hybrid combined interval is formed).

### 3. NLO Exclusive Photoproduction Kernel, IA Baseline Uncertainty, Shuvaev Skewness & Evolution Benchmarks (`verify.py` Sections `[3]`–`[5]`)
We implement the Ivanov–Schäfer–Szymanowski–Krasnikov (`hep-ph/0401131`, Erratum 2015) NLO gluon and quark-singlet hard-scattering amplitudes $\mathcal{I}_g(\xi, \mu_F, \mu_R)$ and $\mathcal{I}_q(\xi, \mu_F)$ in the **forward-GPD limit** ($H_g(x, \xi) = xg(x), H_q^S(x, \xi) = \sum_{q=u,d,s,c}[q(x)+\bar q(x)]$, matching `arXiv:2203.11613` and `arXiv:2303.03007` Fig. 7 "nPDF" curves), with $y = (x-\xi)/(2\xi)$ and $\xi = M_V^2/(2W^2 - M_V^2)$:
$$\mathcal{I}_g = \int_{-1/2}^{y_{\max}} \frac{dy}{y(1+y)}\left[\alpha_s(\mu_R) + \frac{\alpha_s^2(\mu_R)}{4\pi}f_g(y)\right] F^g(\xi(1+2y)), \qquad \mathcal{I}_q = \frac{\alpha_s^2(\mu_R) C_F}{\pi}\int_{-1/2}^{y_{\max}} \frac{dy}{1+2y}f_q(y)\, x\Sigma(\xi(1+2y)).$$
To eliminate float64 catastrophic cancellation among the $O(1/y^2)$ terms in $f_g(y)$ near $y \to 0$, we separate the closed-form $\ln^2(-y)$ and $\ln(-y)$ coefficients and extract the holomorphic Puiseux expansion of $t\cdot f_{g,\mathrm{rem}}(-t^2)$ ($t = \sqrt{-y}$) via 64-point Cauchy FFT on $|t| = 0.32$ for $|y| < 0.06$, deforming the $F(\xi)$ piece onto the upper semicircle $y = \delta e^{i\theta}$ ($\theta: \pi \to 0$) and subtracting $F(\xi)$ along $[-\delta, +\delta]$. Contour $\delta$-independence between $\delta = 0.02$ and $0.08$ holds to $2.17 \times 10^{-6}$ on analytic test functions and $3.47 \times 10^{-5}$ on the embedded `CT18ANLO` spline.

Following Eskola et al. (`arXiv:2303.03007`, Eqs. 17–20), the rapidity-binned coherent nuclear suppression factor is computed via the data-driven NLO ratio:
$$S_V(\Delta y) = \frac{\int_{\Delta y} dy \sum_{\pm} \left[k_\pm \frac{dN_\gamma^{\mathrm{Pb}}}{dk_\pm}\right] \sigma_{\mathrm{IA}}(\gamma\mathrm{Pb}\to V\mathrm{Pb}; W_\pm)\,\frac{|\mathcal{I}_g^{\mathrm{Pb}}(W_\pm) + \mathcal{I}_q^{\mathrm{Pb}}(W_\pm)|^2}{|\mathcal{I}_g^{p}(W_\pm) + \mathcal{I}_q^{p}(W_\pm)|^2}}{\int_{\Delta y} dy \sum_{\pm} \left[k_\pm \frac{dN_\gamma^{\mathrm{Pb}}}{dk_\pm}\right] \sigma_{\mathrm{IA}}(\gamma\mathrm{Pb}\to V\mathrm{Pb}; W_\pm)},$$
with Glauber-convolved Weizsäcker–Williams photon flux ($\sigma_{NN} = 90\;\mathrm{mb}$), Woods–Saxon form-factor integral $\int_{|t_{\min}|}^{0.35} dt\,|F_{\mathrm{Pb}}(-t)|^2$ (Eskola radius $R_{\mathrm{Pb}} = 6.494\;\mathrm{fm}$, cross-checked against De Vries $6.624 \pm 0.035\;\mathrm{fm}$, $1.13\%$ shift), and Kryshen's HERA $\gamma p \to \Upsilon p$ parametrization (`arXiv:2303.03007`, Eq. 18), reproducing `arXiv:2303.03007` Fig. 7 at $y=0$ to $\sim 1.5\%$ ($16.97, 14.48, 12.91\;\mu\mathrm{b}$ for $\mu = m_b/2, m_b, 2m_b$ vs. $\sim 17.2, 14.7, 13.1\;\mu\mathrm{b}$).

**IA baseline uncertainty, EMD veto systematics, and Shuvaev GPD skewness treatment**:
- CMS (`arXiv:2604.05814`) explicitly notes that its quoted errors on $S_\Upsilon$ ($0.25 \pm 0.06\;\text{(stat)} \pm 0.02\;\text{(syst)} = 0.25 \pm 0.07\;\text{(tot)}$ in $|y| < 1$) and $R_g^{\mathrm{Pb}}$ are experimental only and **do not include any uncertainty in the IA baseline**. Comparing Kryshen's HERA IA baseline ($26.55\;\mu\mathrm{b}$ at $R=6.494\;\mathrm{fm}$; $25.42\;\mu\mathrm{b}$ at De Vries $6.624\;\mathrm{fm}$) against CMS's implied baseline ($5.33/0.25 = 21.32\;\mu\mathrm{b}$, ratios $1.245$ and $1.192$; and $278.4$ vs. $213.8\;\mathrm{nb}$ at $W = 217.92\;\mathrm{GeV}$, ratio $1.302$), and noting the subleading inclusive-`AnAn` exclusivity-veto bias from accompanying electromagnetic ion dissociation (`arXiv:2604.19879`, which reduces $n^\gamma_{0nXn}$ by $20\text{--}25\%$ and $n^\gamma_{XnXn}$ by $45\text{--}50\%$), we headline all tensions with a D'Agostini-free multiplicative log-normal $\pm 20\%$ IA nuisance parameter $\ln\alpha \sim \mathcal{N}(0, \sigma_{\mathrm{IA}}^2)$ minimizing $[(\alpha c_{\mathrm{th}} - y_{\mathrm{obs}})^2 / (\sigma_{\mathrm{obs}}^2 + (\alpha \sigma_{\mathrm{th,dn}})^2) + (\ln\alpha / \sigma_{\mathrm{IA}})^2]^{1/2}$. Varying $\sigma_{\mathrm{IA}} \in \{15\%, 20\%, 25\%, 30\%\}$ shifts `TUJU21 (NNLO)` from $4.79\sigma \to \mathbf{4.23\sigma} \to 3.75\sigma \to 3.35\sigma$ (`TUJU21 (NLO)`: $4.61\sigma \to \mathbf{4.03\sigma} \to 3.55\sigma \to 3.16\sigma$; `nCTEQ15HQ`: $3.91\sigma \to \mathbf{3.45\sigma} \to 3.06\sigma \to 2.74\sigma$).
- Baseline `Section 2` entries and Fit I are evaluated in the **forward-GPD limit** ($H^g(x, \xi=0) = x g(x)$, Shuvaev skewness factor **not** applied), consistent with Eskola et al.'s finding (`arXiv:2303.03007`, §4.3 Fig. 7) that GPD modeling effects largely cancel in the data-driven ratio $R(W)$. Note that CMS defines $S_{\Upsilon(1S)} = \mathrm{Data}/\mathrm{IA}$ as the **cross-section ratio** (quadratic in the scattering amplitude, whereas $R_g^{\mathrm{Pb}} = \sqrt{\sigma^{\mathrm{data}}/\sigma^{\mathrm{IA}}}$ is linear in the amplitude). Crucially, the classic LO Shuvaev skewness factor (`hep-ph/9902410`) $R_g(\lambda) = 2^{2\lambda+3}\Gamma(\lambda+5/2)/[\sqrt{\pi}\,\Gamma(\lambda+4)] \equiv H^g(\xi,\xi)/[(2\xi)\,g(2\xi)]$ is referenced to $x_{\mathrm{LO}} = 2\xi$, whereas our forward-GPD NLO baseline already evaluates $x g(x)$ at $x = \xi$ at the leading pole $y=0$ ($\xi g(\xi) = 2^{+\lambda} (2\xi) g(2\xi)$ for $x g(x) \propto x^{-\lambda}$). The exact leading-edge Shuvaev skewness factor **relative to the forward-GPD limit $\xi g(\xi)$** is therefore $\tilde{R}_g(\lambda) \equiv H^g(\xi, \xi)/[\xi g(\xi)] = 2^{-\lambda} R_g(\lambda) = 2^{\lambda+3}\Gamma(\lambda+5/2)/[\sqrt{\pi}\,\Gamma(\lambda+4)]$ (verified numerically to $10^{-6}$ against the exact Shuvaev integral Eq. (15) of `arXiv:2303.03007` on $x^{-0.25}$: $1.041978$ vs. $1.041978$; using $R_g(\lambda)$ instead of $\tilde{R}_g(\lambda)$ on a forward-GPD baseline would double-count $2^{2(\lambda_{\mathrm{Pb}}-\lambda_p)}$). Evaluating $[\tilde{R}_g(\lambda_{\mathrm{Pb}})/\tilde{R}_g(\lambda_p)]^2$ at midrapidity $\xi_{\mathrm{mid}} = 9.43 \times 10^{-4}$ across all five global nPDF families—and cross-checking both node-by-node/member-by-member across $|y|<1$ and against the **exact full NLO Shuvaev integral transform** (`arXiv:2303.03007`, Eqs. 8, 12, 15 for both gluon and quark-singlet GPDs)—yields: `TUJU21 (NNLO)` $0.9911$ ($-0.89\%$, $S_\Upsilon = 0.912^{+0.186}_{-0.145}$, IA pull $4.20\sigma$, node $4.20\sigma$, exact NLO `nGPD/nPDF` $= 0.9929 \to 0.914$, $4.21\sigma$, IA scan 15–30%: $4.75\sigma/4.20\sigma/3.72\sigma/3.32\sigma$); `TUJU21 (NLO)` $0.9912$ ($-0.88\%$, $S_\Upsilon = 0.841^{+0.138}_{-0.115}$, IA pull $4.00\sigma$, node $4.00\sigma$, exact NLO $= 0.9937 \to 0.843$, $4.01\sigma$, scan $4.57\sigma/4.00\sigma/3.53\sigma/3.14\sigma$); `nCTEQ15HQ` $0.9924$ ($-0.76\%$, $S_\Upsilon = 0.724^{+0.169}_{-0.108}$, IA pull $3.43\sigma$, node $3.42\sigma$, exact NLO $= 0.9972 \to 0.728$, $3.44\sigma$, scan $3.88\sigma/3.43\sigma/3.04\sigma/2.72\sigma$; `symm38` $0.724$, $2.58\sigma$); `nNNPDF3.0` $0.9852$ ($-1.48\%$, $S_\Upsilon = 0.472^{+0.112}_{-0.090}$, IA pull $1.96\sigma$, node $1.95\sigma$, exact NLO $= 0.9814 \to 0.470$, $1.94\sigma$); `EPPS21` $0.9891$ ($-1.09\%$, $S_\Upsilon = 0.513^{+0.163}_{-0.298}$, IA pull $1.29\sigma$, node $1.28\sigma$, exact NLO $= 0.9944 \to 0.515$, $1.30\sigma$). Scale bands ($\mu \in [m_b/2, 2m_b]$) are: `nCTEQ15HQ` $[0.688, 0.817]$, `TUJU21 (NNLO)` $[0.898, 0.954]$, `TUJU21 (NLO)` $[0.815, 0.891]$, `nNNPDF3.0` $[0.442, 0.576]$, and `EPPS21` $[0.465, 0.610]$.

**NLO coherent $J/\psi$ breakdown & scheme-consistent $\Upsilon(1S)$ evolution benchmarks**:
- Across the 9 ALICE 2023 energies ($W = 19.12\text{--}813.05\;\mathrm{GeV}$), NLO coherent $J/\psi$ exhibits severe LO/NLO gluon cancellation: quarks carry $65.0\%\text{--}74.1\%$ of the amplitude for $W \ge 97\;\mathrm{GeV}$ (vs. $11.4\%$ for $\Upsilon(1S)$ at $\mu=m_b$), the scale variation over $\mu \in [1.55, 3.10]\;\mathrm{GeV}$ spans $2.79\times$ in $R'R$ at $W = 124.7\;\mathrm{GeV}$, and at $W = 24.55\text{--}31.53\;\mathrm{GeV}$ ($x = 9.7\times 10^{-3}\text{--}1.6\times 10^{-2}$) the NLO integral lifts `EPPS21` from LO $R_g(2.4) = 0.563\text{--}0.718$ to $\sqrt{R'R}(\mu=2.39) = 0.994\text{--}1.045$ (matching ALICE $0.953\text{--}0.984$, a $+0.25\text{ to }+0.45$ upward bias if LO-IA $S_{\mathrm{Pb}}^{J/\psi}$ is equated with $\overline{\mathrm{MS}}$ NLO $R_g$). Even at the conditional KLP-soft floor, NLO $J/\psi$ predicts $\sqrt{R'R}(124.7\;\mathrm{GeV}) \in [0.6985, 0.7712]$ across $\mu \in [1.55, 3.10]\;\mathrm{GeV}$, straddling ALICE 2023 ($0.6427$) and ATLAS 2025 ($0.755$). Accordingly, earlier LO-IA $J/\psi \to \Upsilon$ evolution runs are withdrawn.
- Evolving scheme-consistent $\overline{\mathrm{MS}}$ NLO initial conditions from $Q_0^2 = 2.4\;\mathrm{GeV}^2$ to $\mu \in \{m_b/2, m_b, 2m_b\}$ confirms **no linear vs. nonlinear discrimination**: linear 2-loop DGLAP from `KLP soft` yields $S_\Upsilon(|y|<1) = 0.2782$ ($[0.2299, 0.3306]$, IA pull $0.32\sigma$; `KLP hard`: $0.3074$, IA pull $0.63\sigma$), while nonlinear GLR–MQ from `EPPS21` central yields $0.3969$ ($r_0 = 1.25\;\mathrm{fm}$, IA pull $1.47\sigma$) and $0.3736$ ($r_0 = 1.12\;\mathrm{fm}$, IA pull $1.26\sigma$).

### 4. D'Agostini-Free Tolerance-Aware Profiling, Bayesian Reweighting, Width Decomposition & $A$-Dependence (`verify.py` Sections `[6]`–`[7]`)
For Hessian sets (`EPPS21` $N_{\mathrm{eig}}=24, T=33$; `nCTEQ15HQ` $N_{\mathrm{eig}}=19$ true pairs, $T=35$; `TUJU21 NLO/NNLO` [`arXiv:2112.11904`, `arXiv:2207.04654`] $N_{\mathrm{eig}}=16, T=50$), we solve the linear and quadratic Paukkunen–Zurita equations (`arXiv:1402.6623`, §3):
$$\chi^2_{\mathrm{new}}(\vec w) = T \sum_{k=1}^{N_{\mathrm{eig}}} w_k^2 + \big(\vec y(\vec w) - \vec y_{\mathrm{exp}}\big)^T C^{-1}\big(\vec y(\vec w) - \vec y_{\mathrm{exp}}\big), \qquad y_i(\vec w) = y_i[S_0] + \sum_k \big(D_{ik}^{(1)} w_k + D_{ik}^{(2)} w_k^2\big),$$
propagating rotated 90% CL eigenvectors coherently to all nuclei $A \in \{12, 16, 56, 131, 197, 208\}$. For `nNNPDF3.0` ($200$ correlated Pb+$p$ replicas), we evaluate Giele–Keller ($\omega_k \propto e^{-\chi_k^2/2}$) and Ball–Forte weights, $N_{\mathrm{eff}} = \exp(-\sum_k p_k \ln p_k)$, and midpoint-CDF 90% CL quantiles. Multiplicative systematics on CMS $\Upsilon(1S)$ ($3.3\%$ lumi/BR/eff, $5\%$ flux, $\pm 20\%$ IA) use the D'Agostini-free $t_0$ covariance (`arXiv:0912.2276`, evaluated on prior theory; cross-checked within $\le 0.003$ in $R_g^{\mathrm{Pb}}$ against direct marginalized/profiled log-normal IA nuisance, whereas naive data-covariance biases $R_g^{\mathrm{Pb}}$ downward by $-0.012\text{ to }-0.015$).

**Three-stage `nNNPDF3.0` 90% CL width decomposition at $^{208}\mathrm{Pb}$, $x = 10^{-3}$** (separating positivity/KLP filtering from CMS data impact):

| $Q^2\;[\mathrm{GeV}^2]$ | Raw prior (200) | Pos-filtered prior (155, *no CMS*) | Pos-filtered + CMS Fit I (GK) | Filter-only change | **CMS data-only change** | Unfiltered all 200 + CMS (data-only) |
|---:|---:|---:|---:|---:|---:|---:|
| $2.4$ | $0.4695$ | $0.3920$ | $0.3450$ | $-16.5\%$ | **$-12.0\%$** | $0.5121$ ($+9.1\%$) |
| **$22.4$** | **$0.1355$** | **$0.1119$** | **$0.1004$** | **$-17.4\%$** | **$-10.3\%$** | $0.1253$ ($-7.5\%$) |
| $100.0$ | $0.1010$ | $0.0858$ | $0.0781$ | $-15.0\%$ | **$-9.0\%$** | $0.0895$ ($-11.4\%$) |

(At $Q^2=22.4\;\mathrm{GeV}^2$, KLP-filtered prior [120 replicas] has width $0.1087$ [$-19.8\%$ filter] $\to$ KLP+CMS $0.0960$ [$-11.7\%$ data]; at $x=10^{-4}, Q^2=2.4\;\mathrm{GeV}^2$, unfiltered CMS reweighting blows up to $[-1.487, 0.494]$ while positivity/KLP filtering restores $[+0.133, 0.491]$ / $[+0.272, 0.502]$.)

**Correlated $A$-dependence & Fit II diagnostic**: Under clean Fit I ($x=10^{-3}, Q^2=22.4\;\mathrm{GeV}^2$), `EPPS21` (`0.742+0.102-0.172`) and pos-filtered `nNNPDF3.0` (`0.731+0.048-0.053`) converge at $^{208}\mathrm{Pb}$ (and at $100\;\mathrm{GeV}^2$: `0.804+0.074-0.128` vs. `0.800+0.037-0.041`), but stay separated by $0.17$ at $^{16}\mathrm{O}$ (`EPPS21`: `0.796+0.120-0.224` vs. pos-`nNNPDF3.0`: `0.966+0.089-0.116`, both above the conditional $^{16}\mathrm{O}$ `ev(KLPs)` floor `0.7354`). Attempting a naive joint LO-IA $J/\psi$ + NLO $\Upsilon(1S)$ fit (Fit II, 17 points, with exact $6\times 6$ `CMS 2023` covariance, 5-source `ALICE 2023` covariance, and $10\%$ correlated NLO/skewness systematic) triggers severe scheme-mismatch tension (`EPPS21`: $\chi^2(17\;\text{pts}) = 326.4 \to 184.7$, $\chi^2/17 = 10.86$, $P/T = 1.241$; `nNNPDF3.0`: $\chi^2(17\;\text{pts}) = 42.1$, $N_{\mathrm{eff}} = 1.2/200$), pulls $R_g^{\mathrm{Pb}}(10^{-3}, 2.4)$ upward ($0.388 \to 0.560$, $0.592$ with ATLAS 2025), and omitting $T=33$ ($T=1$, as in `arXiv:2502.09063`) artificially shrinks the 90% CL width at $Q^2=2.4\;\mathrm{GeV}^2$ by an extra $2.4\times$ ($\times 0.17$ vs. $\times 0.42$).

---

## Verification

`verify.py` is 100% self-contained (Python 3 stdlib + `numpy` + `scipy` only; zero network calls; zero external file I/O; raw published LHAPDF6 knots packed as pure JSON + `float32` binary with SHA-256 provenance hashes and zero `pickle`, plus verbatim HEPData tables). Executed offline from `/tmp` (`python3 -W error verify.py`), it reproduces every number in `SOLUTION.md` and `CHANGES.md` and passes all assertions with zero warnings in **~11.7 seconds** with exit code `0`:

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
  Convention: Baseline S_Upsilon values below use the forward-GPD limit (Shuvaev skewness NOT applied,
  matching Eskola et al. 2303.03007 Fig. 7 'nPDF' and Fit I). Headline pulls include a D'Agostini-free
  log-normal +/-20% IA baseline uncertainty (CMS 2604.05814 explicitly omits IA uncertainty from S_Upsilon);
  Shuvaev-rescaled S_Upsilon and IA-inclusive pulls are reported explicitly for all five sets below.
  IA Baseline Discrepancy (|y|<1): Kryshen(R=6.494)=26.55 ub / DeVries(6.624)=25.42 ub vs CMS implied=21.32 ub (ratios=1.245/1.192)
  IA Baseline Discrepancy (W=217.92 GeV): Kryshen=278.4 nb vs CMS implied=213.8 nb (ratio=1.302)
  Eskola (2303.03007) Fig. 7 data-driven y=0 benchmark: m_b/2=16.97, m_b=14.48, 2m_b=12.91 ub (ref: ~17.2, ~14.7, ~13.1)
  CMS Table 2 R_g^Pb rescaled to Kryshen IA (278.4 nb): 0.482 ± 0.103 (vs CMS published 0.55 ± 0.12)
  TUJU21 (NNLO)    [fwd-GPD]: S_bin1=0.920+0.187-0.147 [scale 0.898..0.954] | S_bin2=0.943+0.187-0.149 | IA-incl pull (logN 20%): 4.23σ (vs Kryshen IA: 5.10σ; CMS exp-only no-IA: 5.91σ)
  TUJU21 (NLO)     [fwd-GPD]: S_bin1=0.848+0.140-0.116 [scale 0.815..0.891] | S_bin2=0.865+0.146-0.125 | IA-incl pull (logN 20%): 4.03σ (vs Kryshen IA: 4.93σ; CMS exp-only no-IA: 6.03σ)
  nCTEQ15HQ (NLO)  [fwd-GPD]: S_bin1=0.730+0.171-0.109 [scale 0.688..0.817] | S_bin2=0.737+0.198-0.127 | IA-incl pull (logN 20%): 3.45σ (vs Kryshen IA: 4.32σ; CMS exp-only no-IA: 4.97σ)
  nNNPDF3.0 (NLO)  [fwd-GPD]: S_bin1=0.479+0.114-0.091 [scale 0.442..0.576] | S_bin2=0.509+0.098-0.107 | IA-incl pull (logN 20%): 2.01σ (vs Kryshen IA: 2.81σ; CMS exp-only no-IA: 2.75σ)
  EPPS21 (NLO)     [fwd-GPD]: S_bin1=0.518+0.165-0.301 [scale 0.465..0.610] | S_bin2=0.525+0.164-0.281 | IA-incl pull (logN 20%): 1.31σ (vs Kryshen IA: 1.62σ; CMS exp-only no-IA: 1.37σ)
  nCTEQ15HQ LHAPDF symm38 check: S_bin1=0.730±0.256 | IA-incl pull (logN 20%): 2.59σ (Shuvaev-rescaled: 0.724, 2.58σ; CMS exp-only no-IA: 2.81σ)
  Woods-Saxon R_Pb ±0.035 fm IA shift (|y|<1): 25.42 -> 25.13 ub (1.13%)
  Shuvaev GPD skewness check (NOT applied in fwd-GPD baseline; relative to xi*g(xi), R_tilde_g(lam)=2^(-lam)*R_g(lam); power-law check lam=0.25: num=1.041978 vs an=1.041978):
    TUJU21 (NNLO)   : [R_tilde_g(Pb)/R_tilde_g(p)]^2=0.9911 (-0.89%) -> S_bin1=0.912+0.186-0.145 | IA-incl pull: 4.20σ (node: 0.912/4.20σ; exact NLO nGPD/nPDF=0.9929 -> 0.914/4.21σ; Kryshen IA: 5.07σ)
    TUJU21 (NLO)    : [R_tilde_g(Pb)/R_tilde_g(p)]^2=0.9912 (-0.88%) -> S_bin1=0.841+0.138-0.115 | IA-incl pull: 4.00σ (node: 0.841/4.00σ; exact NLO nGPD/nPDF=0.9937 -> 0.843/4.01σ; Kryshen IA: 4.90σ)
    nCTEQ15HQ (NLO) : [R_tilde_g(Pb)/R_tilde_g(p)]^2=0.9924 (-0.76%) -> S_bin1=0.724+0.169-0.108 | IA-incl pull: 3.43σ (node: 0.723/3.42σ; exact NLO nGPD/nPDF=0.9972 -> 0.728/3.44σ; Kryshen IA: 4.29σ)
    nNNPDF3.0 (NLO) : [R_tilde_g(Pb)/R_tilde_g(p)]^2=0.9852 (-1.48%) -> S_bin1=0.472+0.112-0.090 | IA-incl pull: 1.96σ (node: 0.473/1.95σ; exact NLO nGPD/nPDF=0.9814 -> 0.470/1.94σ; Kryshen IA: 2.76σ)
    EPPS21 (NLO)    : [R_tilde_g(Pb)/R_tilde_g(p)]^2=0.9891 (-1.09%) -> S_bin1=0.513+0.163-0.298 | IA-incl pull: 1.29σ (node: 0.512/1.28σ; exact NLO nGPD/nPDF=0.9944 -> 0.515/1.30σ; Kryshen IA: 1.60σ)
  IA baseline uncertainty sensitivity scan for TUJU21 & nCTEQ15HQ (log-normal IA = 15%, 20%, 25%, 30%):
    TUJU21 (NNLO)    fwd-GPD: 15%=4.79σ | 20%=4.23σ | 25%=3.75σ | 30%=3.35σ  ||  Shuvaev: 15%=4.75σ | 20%=4.20σ | 25%=3.72σ | 30%=3.32σ
    TUJU21 (NLO)     fwd-GPD: 15%=4.61σ | 20%=4.03σ | 25%=3.55σ | 30%=3.16σ  ||  Shuvaev: 15%=4.57σ | 20%=4.00σ | 25%=3.53σ | 30%=3.14σ
    nCTEQ15HQ (NLO)  fwd-GPD: 15%=3.91σ | 20%=3.45σ | 25%=3.06σ | 30%=2.74σ  ||  Shuvaev: 15%=3.88σ | 20%=3.43σ | 25%=3.04σ | 30%=2.72σ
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
    KLP soft floor      + DGLAP     : S_bin1=0.2782 (IA-incl logN 20%: 0.32σ; CMS exp-only: +0.40σ) | W=217.92 NLO sqrt(R'R)=0.5275 vs Rg(9.30e-4)=0.5589
    KLP hard floor      + DGLAP     : S_bin1=0.3074 (IA-incl logN 20%: 0.63σ; CMS exp-only: +0.82σ) | W=217.92 NLO sqrt(R'R)=0.5545 vs Rg(9.30e-4)=0.5827
    EPPS21 central      + GLR(1.25) : S_bin1=0.3969 (IA-incl logN 20%: 1.47σ; CMS exp-only: +2.10σ) | W=217.92 NLO sqrt(R'R)=0.6307 vs Rg(9.30e-4)=0.6790
    EPPS21 central      + GLR(1.12) : S_bin1=0.3736 (IA-incl logN 20%: 1.26σ; CMS exp-only: +1.77σ) | W=217.92 NLO sqrt(R'R)=0.6119 vs Rg(9.30e-4)=0.6634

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
  --- FIT II (LO-IA J/psi + NLO Upsilon) Scheme-Mismatch & T=1 Bug Diagnostic ---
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
ALL ASSERTIONS PASSED SUCCESSFULLY in 11.66 seconds (exit 0).
==========================================================================
```

---

## Sources

Every source below was directly opened and verified:
1. M. A. C. Lamont, DESY-PROC-2014-04/44 (2014) 242, DOI `10.3204/DESY-PROC-2014-04/44`, https://www-library.desy.de/preparch/desy/proc/proc14-04/44.pdf
2. F. Jonas et al., EPJC (2026) §2, `arXiv:2602.15928` (https://arxiv.org/abs/2602.15928)
3. DOE/NSF NSAC, 2023 Long Range Plan §3.4.1.4 (pp. 42–43), https://nuclearsciencefuture.org/wp-content/uploads/2024/03/23-G06476-2024-LRP-8.5x11-pcg-v1.5-3.14.24.pdf
4. CMS, PRL (2026), DOI `10.1103/ll3f-l5xv`, `arXiv:2604.05814` (https://arxiv.org/abs/2604.05814); HEPData `10.17182/hepdata.165283` (https://www.hepdata.net/record/165283)
5. CMS, PRL 131 (2023) 262301, `arXiv:2303.16984` (https://arxiv.org/abs/2303.16984); HEPData `10.17182/hepdata.138867` (https://www.hepdata.net/record/138867)
6. ALICE, JHEP 10 (2023) 119, `arXiv:2305.19060` (https://arxiv.org/abs/2305.19060); HEPData https://www.hepdata.net/record/ins2666011
7. ATLAS (2025), `arXiv:2509.04135` (https://arxiv.org/abs/2509.04135); HEPData https://www.hepdata.net/record/ins2966819
8. K. J. Eskola et al. (EPPS21), EPJC 82 (2022) 413, `arXiv:2112.12462` (https://arxiv.org/abs/2112.12462); LHAPDF6: https://lhapdfsets.web.cern.ch/current/
9. R. Abdul Khalek et al. (nNNPDF3.0), EPJC 82 (2022) 507, `arXiv:2201.12363` (https://arxiv.org/abs/2201.12363)
10. P. Duwentäster et al. (nCTEQ15HQ), PRD 105 (2022) 114043, `arXiv:2204.09982` (https://arxiv.org/abs/2204.09982)
11. I. Helenius et al. (TUJU21), PRD 105 (2022) 094031, `arXiv:2112.11904` (https://arxiv.org/abs/2112.11904) & DIS2022 `arXiv:2207.04654` (https://arxiv.org/abs/2207.04654)
12. nCTEQ (nCTEQ26, 2026), `arXiv:2610.13633` (https://arxiv.org/abs/2610.13633)
13. D. Yu. Ivanov et al., EPJC 34 (2004) 297 & Err. 75 (2015) 75, `arXiv:hep-ph/0401131` (https://arxiv.org/abs/hep-ph/0401131)
14. A. G. Shuvaev et al., PRD 60 (1999) 014015, DOI `10.1103/PhysRevD.60.014015`, `arXiv:hep-ph/9902410` (https://arxiv.org/abs/hep-ph/9902410)
15. K. J. Eskola et al., PRC 106 (2022) 035202 `arXiv:2203.11613` (https://arxiv.org/abs/2203.11613) & EPJC 83 (2023) 758 `arXiv:2303.03007` (https://arxiv.org/abs/2303.03007)
16. B. Z. Kopeliovich et al., PRC 79 (2009) 044904, `arXiv:0811.2210` (https://arxiv.org/abs/0811.2210)
17. J. Rausch, V. Guzey, M. Klasen, PRD 107 (2023) 054003, `arXiv:2211.14094` (https://arxiv.org/abs/2211.14094)
18. H. Paukkunen, P. Zurita, JHEP 12 (2014) 100, `arXiv:1402.6623` (https://arxiv.org/abs/1402.6623)
19. R. D. Ball et al., JHEP 05 (2010) 075, `arXiv:0912.2276` (https://arxiv.org/abs/0912.2276)
20. V. Guzey, M. Strikman, PRC 110 (2024) 045201, `arXiv:2404.17476` (https://arxiv.org/abs/2404.17476)
21. P. Lu et al. (2025), `arXiv:2502.09063` (https://arxiv.org/abs/2502.09063)
22. M. Dyndal, L. A. Harland-Lang (2026), `arXiv:2604.19879` (https://arxiv.org/abs/2604.19879)

---

## Comparison with known results

**Earlier GitHub Submissions:** Searching `OpenRSI-Foundation/physics-commons` (2026-12-30) for `"[PC-211]"` returned only our own open Issue **#11536** (updated here).

**Quantitative Comparison with Published Results:**

| Benchmark | Published Result | What Is New Here |
|---|---|---|
| **Global nPDFs & CMS $\Upsilon(1S)$** (`2112.12462`, `2201.12363`, `2204.09982`, `2112.11904`, `2610.13633`, `2604.05814`) | At $(10^{-3},22.4)$: `EPPS21` $0.752^{+0.094}_{-0.177}$, `nNNPDF3.0` $0.749^{+0.069}_{-0.067}$ (width $0.1355$), `nCTEQ15HQ` $0.880^{+0.097}_{-0.065}$, `TUJU21` $0.929$/$0.963$; `nCTEQ26` omits UPCs; CMS (`2604.05814`) checked `EPPS21`/`EPS09` only & omitted IA error. | 5-family NLO & D'Agostini-free assimilation with $\pm20\%$ log-normal IA error (fwd-GPD + Shuvaev): disfavors `TUJU21 NLO/NNLO` at **$4.03\text{--}4.23\sigma$** (**$4.00\text{--}4.20\sigma$** skewed; exact NLO **$4.01\text{--}4.21\sigma$**; $4.93\text{--}5.10\sigma$ vs. Kryshen IA) & `nCTEQ15HQ` at $3.45\sigma$ ($2.59\sigma$ `symm38`); `EPPS21` $\to 0.742^{+0.102}_{-0.172}$, pos-`nNNPDF3.0` $\to 0.731^{+0.048}_{-0.053}$ (**width $0.1355\to 0.1119$ [$-17.4\%$ filter] $\to 0.1004$ [$-10.3\%$ CMS]**); exposes $19\text{--}25\%$ IA offset & negative tails. |
| **Conditional unitarity & CMS $R_g^{\text{Pb}}$** (`0811.2210`, `2604.05814`) | KLP (`0811.2210`): fixed $Q_0^2=1.69\,\text{GeV}^2$; CMS: LO-IA $R_g^{\text{Pb}}=0.55\pm0.12\pm0.02$ (no IA error). | Proves $U_{gq},U_{gg}\ge0$ numerically; **conditional** 2-loop DGLAP/LP lower bounds at $x=9.30\times10^{-4}$ ($A=12\text{--}208$; Pb $22.4$: `0.2259` `q-only`, `0.3701` `KLP(nocap)`, `0.5775` `LP(KLP+cap)`, `0.5589` `ev(KLPs)`). CMS $0.55$ ($-0.07\sigma$) is consistent (NLO $\sqrt{R'R}=0.5275$). |
| **$J/\psi$ & evolution** (`2502.09063`, `2211.14094`) | `2502.09063`: $T=1$ LO-IA $J/\psi$ fit; `2211.14094`: Au GLR–MQ without $\Upsilon(1S)$. | Quantifies NLO $J/\psi$ breakdown ($65\text{--}74\%$ quarks, $2.79\times$ scale swing, $+0.25\text{--}0.45$ bias), $2.4\times$ $T=1$ over-narrowing, & shows DGLAP (`0.2782`) & GLR–MQ (`0.3969/0.3736`) both match CMS (**no discrimination**). |
| **Light-ion $A$-dep.** (`2602.15928`) | Prior $^{16}\text{O}$ spread without UPCs. | Fit I leaves $^{16}\text{O}$ split by $0.17$ (`0.796` vs. `0.966`, both $>0.7354$ `ev(KLPs)`). |
