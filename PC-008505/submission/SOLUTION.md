# PC-8505: Survival, Height, and Sensitivity Budget of the Predicted Low-Energy Net-Proton Kurtosis Peak in Central Au+Au Collisions

## Result

We establish an exact analytical cumulant-transfer theorem composing inhomogeneous Cooper–Frye kinematic acceptance, binomial baryon-to-free-proton projection (including hyperon feed-down and light-nuclei coalescence), and global baryon-number conservation via the Subensemble Acceptance Method 3.0 (SAM-3.0), and evaluate full collision-energy curves and topological prominences across equilibrium QCD susceptibility inputs from fRG-LEFT (`arXiv:2308.15508`), direct evaluation of the 4D constant-entropy lattice EoS equations (`arXiv:2610.20806`), and DSE-QCD (`arXiv:2504.05099`, `arXiv:2603.09336`), combined with the **energy-dependent** SMASH hadronic afterburner ratios of Lin et al. (`arXiv:2608.28299`) and independent microscopic hadronic rapidity diffusion for STAR experimental cuts in 0–5% central Au+Au collisions.

### 1. Exact Inhomogeneous Binomial–SAM-3.0 Cumulant-Transfer Theorem (Theorem 1)
For a freeze-out hypersurface $\Sigma$ of locally independent grand-canonical cells with uniform local baryon susceptibility ratios $R_{n1}^B = \chi_n^B/\chi_1^B$ (factorial susceptibility ratios $\hat r_2 = R_{21}^B - 1$, $\hat r_3 = R_{31}^B - 3R_{21}^B + 2$, $\hat r_4 = R_{41}^B - 6R_{31}^B + 11R_{21}^B - 6$; negligible antibaryons $N_{\bar B}/N_B \ll 1$, verified below to shift $C_4/C_2$ by $+0.000061$ at $4.9\text{ GeV}$ and $+0.001536$ at $7.7\text{ GeV}$), arbitrary baryon rapidity weight $w(x)$ ($\int_\Sigma w(x)\,dx = 1$), and spatially varying proton-and-acceptance probability $p(x) = q_p f(x) \in [0,1]$ with mean $\bar p = \langle p\rangle$, $\bar q = 1-\bar p$, and central moments $\mu_k^{(p)} = \langle (p(x)-\bar p)^k\rangle = q_p^k \mu_k^{(f)}$, the 16-term quartic SAM-3.0 canonical mapping (`arXiv:2607.01783`, Sec. II.D) collapses **identically** to five terms:
$$C_1^{p,\mathrm{ce}} = \bar p\, B_0, \qquad C_2^{p,\mathrm{ce}} = \bar p\bar q\, B_0 + \mu_2^{(p)} \hat\kappa_2^B, \qquad C_3^{p,\mathrm{ce}} = \bar p\bar q(1-2\bar p)\,B_0 + 3(1-2\bar p)\mu_2^{(p)}\hat\kappa_2^B + \mu_3^{(p)}\hat\kappa_3^B,$$
$$C_4^{p,\mathrm{ce}} = \bar p\bar q(1-6\bar p\bar q)\,B_0 + (7-36\bar p\bar q)\mu_2^{(p)}\hat\kappa_2^B + 6(1-2\bar p)\mu_3^{(p)}\hat\kappa_3^B + \mu_4^{(p)}\hat\kappa_4^B - 3\big(\mu_2^{(p)}\big)^2\frac{(2\hat\kappa_2^B+\hat\kappa_3^B)^2}{\kappa_2^B}.$$
Dividing by $C_2^{p,\mathrm{ce}}$ yields the exact excess above the ideal-gas canonical baseline $(C_4/C_2)_{\mathrm{base}} = 1 - 6\bar p\bar q$:
$$\Delta\!\left(\frac{C_4^{p,\mathrm{ce}}}{C_2^{p,\mathrm{ce}}}\right) \equiv \frac{C_4^{p,\mathrm{ce}}}{C_2^{p,\mathrm{ce}}} - (1 - 6\bar p\bar q) = \frac{6(1-5\bar p\bar q)\,\mu_2^{(p)}\hat r_2 + 6(1-2\bar p)\,\mu_3^{(p)}\hat r_3 + \mu_4^{(p)}\hat r_4 - 3(\mu_2^{(p)})^2\dfrac{(2\hat r_2+\hat r_3)^2}{1+\hat r_2}}{\bar p\bar q + \mu_2^{(p)}\hat r_2}.$$
Three immediate exact corollaries follow:
- **Exact geometric Jensen bounds:** For any thermally smeared profile $f(x) \in [0, p_{p_T}]$ with mean $\bar f = \alpha_V p_{p_T}$, convexity gives $0 \le G_2 \equiv \mu_2^{(f)}/\mu_2^{\mathrm{box}} \le 1$ and $0 \le G_4 \equiv \mu_4^{(f)}/\mu_4^{\mathrm{box}} \le 1$, interpolating continuously between coordinate-space SAM-1.0 ($G_2=G_4=1$) and the signal-erasing uniform binomial limit ($G_2=G_4=0$).
- **Exact 4-body vs 2-body crossover threshold:** The genuine four-baryon term $\mu_4^{(p)}\hat r_4$ equals the two-baryon term $6(1-5\bar p\bar q)\mu_2^{(p)}\hat r_2$ only when $\hat r_4 \ge \hat r_4^{\mathrm{cross}} = 6(1-5\bar p\bar q)(\mu_2^{(p)}/\mu_4^{(p)})\hat r_2$. For STAR cuts at $4.9\text{ GeV}$, $\hat r_4^{\mathrm{cross}} = 428.7$ (FXT) and $154.6$ (Collider), versus actual fRG Set I $\hat r_4 = 11.0$.
- **Exact 2-body cancellation zero (Acceptance Paradox):** At $\bar p_* = (1 - 1/\sqrt{5})/2 = 0.276393$, the leading coefficient $6(1-5\bar p\bar q)$ vanishes identically, explaining why widening rapidity acceptance past $|y| \approx 0.5$ collapses the critical excess in $C_4/C_2$.

### 2. Audited Multi-Model Peak Heights and Energy-Dependent Prominences for STAR Cuts
Every equilibrium QCD susceptibility input is strictly separated by provenance into **Tier A** (complete published or directly evaluated $(R_{21}^B, R_{32}^B, R_{42}^B)$ energy curves with **zero assumed susceptibilities**) and **Tier B** (published $R_{42}^B$ and/or $R_{32}^B$ paired with an **explicitly labeled parametric assumption and sensitivity bracket** for unpublished $R_{21}^B$). Hadronic rescattering along every energy curve uses the **energy-dependent** SMASH excess-survival factor $D_{\mathrm{GCE}}(\sqrt{s_{NN}}) = [(C_4/C_2)_{\mathrm{fin}}-1]/[(C_4/C_2)_{\mathrm{init}}-1]$ digitized directly from `arXiv:2608.28299` Fig. 2 ($0.893 \pm 0.109$ at $3.0\text{ GeV}$, $0.792 \pm 0.031$ at $3.9\text{ GeV}$, $0.672 \pm 0.027$ at $4.9\text{ GeV}$, $0.586 \pm 0.115$ at $7.2\text{ GeV}$, $1.008 \pm 0.217$ at $7.7\text{ GeV}$), cross-checked against both 10,000-draw Monte Carlo error propagation (`MC`) and independent microscopic hadronic rapidity diffusion ($\sigma_{y,\mathrm{diff}} = 0.22$). Topological prominence is defined as $\mathcal{P}_{3.9,7.7} \equiv (C_4/C_2)_{\mathrm{peak}} - \max[(C_4/C_2)_{3.9}, (C_4/C_2)_{7.7}]$ (and we also report $\mathcal{P}_{3.9,7.2}$ in Check 9 to show sensitivity to the noisy $7.2\to 7.7\text{ GeV}$ SMASH point).

#### Table 1 — Tier A Models (Complete Published or Directly Evaluated $(R_{21}^B, R_{32}^B, R_{42}^B)$ Energy Curves; Zero Assumed Susceptibilities)

| Tier A Model & Provenance | Peak $\sqrt{s_{NN}}$ [GeV] & Published / Evaluated $(R_{21}, R_{32}, R_{42})$ | STAR FXT ($-0.5<y<0$, $0.4<p_T<2.0$) FO $\to$ SMASH $D_{\mathrm{GCE}}(s)$ [$\mathcal{P}_{3.9,7.7}$ (MC, $\Pr>0$)] | STAR Collider ($\lvert y\rvert<0.5$, $0.4<p_T<2.0$) FO $\to$ SMASH $D_{\mathrm{GCE}}(s)$ [$\mathcal{P}_{3.9,7.7}$ (MC, $\Pr>0$)] |
|---|---|---|---|
| **fRG Set I, Andronic FO** (`2308.15508` Fig. 10; CEP $98,643\text{ MeV}$) | $5.20$ FXT / $6.00$ Col (`5.2`: $1.687, 3.010, 16.19$; `6.0`: $1.521, 2.424, 8.76$) | $0.885 \to \mathbf{0.810}$ [$+0.035$ ($+0.032\pm0.013$, $98.2\%$); Diff: $+0.053$] | $0.547 \to \mathbf{0.492}$ [$\mathbf{-0.023}$ ($-0.023\pm0.016$, $6.8\%$); Diff: $+0.008$] |
| **fRG Set I, STAR Fit I** (`2308.15508` Fig. 10; CEP $98,643\text{ MeV}$) | $5.20$ FXT / $5.50$ Col (`5.2`: $1.792, 3.291, 18.83$; `5.5`: $1.722, 3.030, 14.71$) | $0.919 \to \mathbf{0.833}$ [$+0.056$ ($+0.056\pm0.009$, $100\%$); Diff: $+0.077$] | $0.566 \to \mathbf{0.501}$ [$+0.012$ ($+0.012\pm0.010$, $87.7\%$); Diff: $+0.035$] |
| **fRG Set I, STAR Fit II** (`2308.15508` Fig. 10; CEP $98,643\text{ MeV}$) | $6.00$ FXT & Col ($1.381, 2.064, 7.18$) | $0.809 \to \mathbf{0.762}$ [$\mathbf{-0.027}$ ($-0.028\pm0.019$, $6.0\%$); Diff: $+0.003$] | $0.510 \to \mathbf{0.469}$ [$\mathbf{-0.060}$ ($-0.061\pm0.018$, $0.0\%$); Diff: $-0.029$] |
| **4D-EoS, Andronic FO** (directly from `2610.20806` eqs.; HIC CP $115,646\text{ MeV}$) | $6.00$ FXT & Col ($1.569, 3.065, 6.77$); at $R_{42}$ peak $5.78$: ($1.364, 3.391, 19.87$) | $0.879 \to \mathbf{0.806}$ [$+0.115$ ($+0.116\pm0.012$, $100\%$); at $5.78$: $0.824\to0.770$] | $0.551 \to \mathbf{0.495}$ [$+0.062$ ($+0.063\pm0.010$, $100\%$); at $5.78$: $0.504\to0.463$] |
| **4D-EoS, Vovchenko FO** (`2610.20806` + `1512.08025` Eqs. 3–4) | $4.80$ FXT & Col ($2.274, 7.398, 76.88$) | $1.068 \to \mathbf{0.936}$ [$+0.267$ ($+0.268\pm0.014$, $100\%$); Diff: $+0.226$] | $0.558 \to \mathbf{0.492}$ [$+0.080$ ($+0.081\pm0.011$, $100\%$); Diff: $+0.081$] |
| **DSE-QCD, Lower FO** (`2504.05099` `nBT3` + `2603.09336` Fig. 3; $u\le 4.0$) | $5.58$ GCE $R_{42}$ peak ($1.132, 1.278, 1.920$) | **No peak ($4.8\to 7.7$):** FO $0.694\to0.712\to0.728$; SMASH **$0.681\to0.698\to0.728$ (strictly monotonic)** | **No peak ($4.8\to 7.7$):** FO $0.384\to0.418\to0.470$; SMASH **$0.374\to0.406\to0.470$ (strictly monotonic)** |
| **DSE-QCD, Upper FO ($s\ge 5.2$)** (`2504.05099` `nBT3` + `2603.09336`, $u\le 4.0$) | $5.2, 6.0, 7.7\text{ GeV}$ (peak $4.79$ has $u=4.24$, see Table 2) | `5.2`: $0.722/0.702$; `6.0`: $0.716/0.703$; `7.7`: $0.715/0.715$ | `5.2`: $0.417/0.401$; `6.0`: $0.431/0.419$; `7.7`: $0.457/0.457$ |
| **DSE-QCD, Andronic FO ($s\ge 6.0$)** (`2504.05099` `nBT3` + Fig. 16 `R42-Frz`, $u\le 4.0$) | $6.0, 7.2, 7.7\text{ GeV}$ (peak $5.28$ has $u=4.36$, see Table 2) | `6.0`: $0.742/0.720$; `7.2`: $0.709/0.707$; `7.7`: $0.698/0.698$ | `6.0`: $0.453/0.433$; `7.2`: $0.445/0.443$; `7.7`: $0.440/0.440$ |

#### Table 2 — Tier B Models (Published $R_{42}^B$ and/or $R_{32}^B$, Explicitly Labeled Parametric $R_{21}^B$ Assumptions & Sensitivity Brackets)

| Tier B Model & Explicit Assumption on Unpublished $R_{21}^B$ | Peak $\sqrt{s_{NN}}$ [GeV] | STAR FXT FO $\to$ SMASH $D_{\mathrm{GCE}}(s)$ [$\mathcal{P}_{3.9,7.7}$ bracket] | STAR Collider FO $\to$ SMASH $D_{\mathrm{GCE}}(s)$ [$\mathcal{P}_{3.9,7.7}$ bracket] |
|---|---|---|---|
| **fRG Set II (`604 MeV`, Andronic FO)** (`2308.15508` Fig. 12 SAM-1.0 inv. $R_{32}, R_{42}$; **ASSUMED** $R_{21}=1+c_{21}(R_{32}-1)$, $c_{21}=0.34\;[0.25\text{--}0.45]$) | $5.00$ FXT / $5.20$ Col (`Fig. 11` $R_{42}=41.93$ at $4.77$: FXT $1.150\to0.995$, Col $0.639\to0.551$) | $1.215\;[1.096\text{--}1.352] \to \mathbf{1.030\;[0.951\text{--}1.122]}$ [$+0.178\;[+0.144\text{ to }+0.216]$] | $0.758\;[0.671\text{--}0.856] \to \mathbf{0.626\;[0.569\text{--}0.691]}$ [$+0.099\;[+0.059\text{ to }+0.143]$] |
| **fRG Set III (`704 MeV`, Andronic FO — CEP-location proxy for `2603.13455` $n_S=0$)** (`2308.15508` Fig. 12 SAM-1.0 inv. $R_{32}, R_{42}$; **ASSUMED** $c_{21}=0.34\;[0.25\text{--}0.45]$) | $6.00$ FXT & Col (`Fig. 11` $R_{42}=4.51$ at $5.08$: FXT $0.772\to0.735$, Col $0.446\to0.419$) | $0.786\;[0.762\text{--}0.815] \to \mathbf{0.747\;[0.732\text{--}0.765]}$ [$\mathbf{-0.007\;[-0.012\text{ to }0.000]}$] | $0.490\;[0.469\text{--}0.515] \to \mathbf{0.457\;[0.443\text{--}0.472]}$ [$\mathbf{-0.039\;[-0.043\text{ to }-0.034]}$] |
| **DSE Upper FO peak (`4.79 GeV`, $u=4.24>4.0$)** (pub. $R_{42}=4.261$; **ASSUMED** $R_{21}\in[1.20,1.45], R_{32}\in[1.35,1.90]$) | $4.79$ | $0.707\text{--}0.774 \to \mathbf{0.690\text{--}0.736}$ (vs `7.7 GeV` SMASH $0.715$: flat to $+0.021$) | $0.395\text{--}0.441 \to \mathbf{0.381\text{--}0.413}$ (strictly below `7.7 GeV` SMASH $0.457$) |
| **DSE Andronic FO peak (`5.28 GeV`, $u=4.36>4.0$)** (pub. $R_{42}=5.447$, `2504.05099` Fig. 16; **ASSUMED** $R_{21}\in[1.20,1.50], R_{32}\in[1.35,2.25]$) | $5.28$ | $0.726\text{--}0.819 \to \mathbf{0.705\text{--}0.766}$ (above `7.7 GeV` dip $0.698$: $+0.007\text{ to }+0.068$) | $0.425\text{--}0.490 \to \mathbf{0.407\text{--}0.450}$ (vs `7.7 GeV` dip $0.440$: $-0.033\text{ to }+0.010$) |

**Core physical answer to PC-8505:**
1. **Survival is strongly cut-, EoS-, freeze-out-, and afterburner-dependent—and energy-dependent rescattering selectively erodes prominence.** Because SMASH damping (`arXiv:2608.28299`) is strongest near the $4.9\text{ GeV}$ peak ($D_{\mathrm{GCE}} = 0.672 \pm 0.027$) while acting more mildly at $3.9\text{ GeV}$ ($D_{\mathrm{GCE}} = 0.792 \pm 0.031$, and in CE actually *raising* $C_4/C_2$ by $+35\%$ from $0.878$ to $1.186$) and leaving $7.7\text{ GeV}$ essentially untouched ($D_{\mathrm{GCE}} = 1.008 \pm 0.217$, CE $1.038 \to 1.039$), energy-dependent rescattering shaves down the peak relative to its flanks:
   - **STAR FXT ($-0.5 < y < 0$, $0.4 < p_T < 2.0\text{ GeV}/c$):** Across our audited Tier A EoS/freeze-out benchmarks near $\mu_{B,\mathrm{CEP}} \approx 643\text{--}660\text{ MeV}$, final SMASH heights span **$C_4/C_2 = 0.698\text{--}0.936$** (freeze-out $0.712\text{--}1.068$). A positive local maximum survives cleanly for **fRG Set I Andronic** ($0.810$, $\mathcal{P}_{3.9,7.7} = +0.035$, MC $\Pr>0 = 98.2\%$), **fRG Set I STAR Fit I** ($0.833$, $+0.056$, $100\%$), **4D-EoS Andronic** ($0.806$ shifted to $6.0\text{ GeV}$, $+0.115$, $100\%$), and **4D-EoS Vovchenko** ($0.936$ at $4.80\text{ GeV}$, $+0.267$, $100\%$). Conversely, the local maximum **flips negative / disappears** for **fRG Set I STAR Fit II** ($\mathcal{P}_{3.9,7.7} = -0.027$, MC $\Pr>0 = 6.0\%$; $\mathcal{P}_{3.9,7.2} = +0.003$), is **strictly monotonic (absent)** over $4.8\text{--}7.7\text{ GeV}$ for **DSE Lower FO** ($0.681 \to 0.728$), and turns negative ($\mathcal{P} = -0.007\;[-0.012\text{ to }0.000]$) across the entire Tier B $c_{21}$ bracket for **fRG Set III (`704 MeV`, CEP-location proxy for $n_S=0$ `2603.13455`)**. Only **4D-EoS Vovchenko** ($0.936$) or Tier B **fRG Set II (`604 MeV`)** ($1.030\;[0.951\text{--}1.122]$) reach $C_4/C_2 \gtrsim 0.94\text{--}1.12$.
   - **STAR Collider ($|y| < 0.5$, $0.4 < p_T < 2.0\text{ GeV}/c$):** Global baryon conservation depresses the canonical baseline to $0.35\text{--}0.40$ and pushes final Tier A SMASH values to **$C_4/C_2 = 0.406\text{--}0.501$** (freeze-out $0.418\text{--}0.566$). Under energy-dependent $D_{\mathrm{GCE}}(s)$, **fRG Set I Andronic flips negative** ($\mathcal{P}_{3.9,7.7} = -0.023$, MC $\Pr>0 = 6.8\%$; $\mathcal{P}_{3.9,7.2} = +0.004$; diffusion $+0.008$), **STAR Fit II** deepens to $-0.060$ ($0\%$), **DSE Lower FO** rises monotonically ($0.374 \to 0.470$), **DSE Upper FO** stays strictly below $7.7\text{ GeV}$ across the full $R_{21}\in[1.20,1.45]$ bracket ($0.381\text{--}0.413 < 0.457$), and Tier B **fRG Set III** gives $-0.039\;[-0.043\text{ to }-0.034]$. Positive Collider prominence survives only for **fRG Set I STAR Fit I** ($+0.012$, MC $\Pr>0 = 87.7\%$), **4D-EoS Andronic** ($0.495$, $+0.062$, $100\%$), **4D-EoS Vovchenko** ($0.492$, $+0.080$, $100\%$, strongly damped by the $-(\mu_2)^2 R_{32}^2$ skewness brake), and Tier B **fRG Set II** ($0.626$, $+0.099$).
2. **Two-body correlation dominance & peak-energy shift:** Because the fourth-cumulant transfer coefficient is triple-diluted by $q_p^3 \cdot p_{p_T}^3 \cdot G_4$ ($\mathcal{T}_4 = 0.0008$ FXT, $0.0016$ Collider at $4.9\text{ GeV}$), **88%–95% of the surviving excess above baseline originates from the two-baryon ($\hat r_2$) critical enhancement alone** ($+0.190/+0.217 = 87.6\%$ FXT, $+0.146/+0.153 = 95.4\%$ Collider; adding three-baryon $\hat r_3$ brings the sum to $100\%$ FXT and $103\%$ Collider), while the genuine four-baryon term ($+0.005$ FXT / $+0.010$ Collider) is cancelled by the negative canonical skewness-squared brake ($-0.005$ FXT / $-0.014$ Collider). Directly as a consequence of $\hat r_2$ dominance, in the **directly evaluated 4D-EoS (`2610.20806`) along Andronic FO**, the observable net-proton $C_4/C_2$ peak shifts from the GCE $R_{42}^B$ peak at $5.78\text{ GeV}$ ($R_{21}=1.364, R_{42}=19.87 \implies \text{SMASH } 0.770/0.463$) to **$6.00\text{ GeV}$**, where $R_{21}^B$ peaks ($R_{21}=1.569, R_{42}=6.77 \implies \text{SMASH } 0.806/0.495$).
3. **Audited sensitivity budget (Check 10, ref. fRG Set I Andronic at $4.9\text{ GeV}$, $D_{\mathrm{GCE}}(4.9)=0.672$):** In FXT (ref. $0.800$, excess $+0.146$), the Tier A EoS/freeze-out envelope spans $0.239$ ($[0.698, 0.936]$; Tier B CEP $604\leftrightarrow 704\text{ MeV}$ at $c_{21}=0.34$ spans $0.283$), closely rivaled by longitudinal baryon geometry ($\eta_{\max}\pm 15\%$: $0.158$; profile shape: $0.149$) and afterburner strength ($D\in[0.50,1.00]$: $0.109$), while omitting thermal rapidity smearing biases $C_4/C_2$ upward by $+0.530$. In Collider (ref. $0.457$, excess $+0.103$), longitudinal geometry (span $0.243\text{--}0.255$) and proton fraction $q_p$ ($0.138$ via baseline shift) exceed both the Tier A EoS/freeze-out envelope ($0.096$: $[0.406, 0.501]$) and the Tier B CEP span ($0.170$).
4. **Optimal experimental cut & methodological audit:** Critical excess in $C_4/C_2$ peaks near $\bar p \approx 0.07\text{--}0.09$ ($-0.7 < y < 0$ or $|y| < 0.35$, with freeze-out excess boosted further to $+0.239$ by lowering $p_{T,\min}$ to $0.2\text{ GeV}/c$ or to $+0.233$ by including protons bound in $d,t,{}^3\text{He},{}^4\text{He}$), whereas widening to $|y| < 0.9$ ($\bar p = 0.214$) drives the freeze-out excess to $+0.008$. We further show that the SAM-2.0 approximation (`2607.26912`) introduces a $+0.28\text{--}0.30$ spurious upward bias at $4.9\text{ GeV}$, and identify a strict SAM-1.0 upper-bound violation ($\bar R_{42}^B/R_{42}^B > 1 - 3\alpha\beta$) between Fig. 4/12 and Fig. 11 of `arXiv:2308.15508` for Sets II and III.

## Claim

improvement of the published record

## Which open part

This work provides an analytical and semi-analytical bridge between equilibrium QCD critical-point susceptibility predictions (`arXiv:2308.15508`, `arXiv:2504.05099`, `arXiv:2603.09336`, `arXiv:2610.20806`, `arXiv:2606.03703`) and experimental net-proton $C_4/C_2$ measurements in 0–5% Au+Au collisions at $\sqrt{s_{NN}} \approx 3\text{--}7.7\text{ GeV}$, specifically quantifying four systematic effects noted as open in `arXiv:2606.03703` (Sec. 3.3), `arXiv:2603.09336`, and `arXiv:2608.28299` (Sec. IV):
1. **Baryon-to-proton conversion at low $\sqrt{s_{NN}}$:** Replaces the unprojected approximation $C_n^p \simeq C_n^B$ used in `2308.15508`, `2603.09336`, `2608.28299`, and `2610.20806` with the inhomogeneous binomial–SAM-3.0 projection of Theorem 1 using a PDG HRG + light-nuclei ($d,t,{}^3\text{He},{}^4\text{He}$) solver anchored to STAR 3 GeV (`2311.11020`) and NA49 (`2007.02463`).
2. **Self-consistent experimental $(y, p_T)$ acceptance:** Replaces the phenomenological SAM-1.0 $\alpha(\sqrt{s_{NN}})$ of `2308.15508` and spherical momentum cut of `2608.28299` with boosted Cooper–Frye thermal+flow acceptance in the published STAR FXT ($-0.5 < y < 0$) and Collider ($|y| < 0.5$) windows ($0.4 < p_T < 2.0\text{ GeV}/c$), extending SAM-3.0 below the $7.7\text{ GeV}$ floor of `2607.26912` and `2608.10238`.
3. **Static longitudinal stopping, $\mu_B(\eta_s)$ inhomogeneity, and finite-$B_0$ conservation:** Parameterizes longitudinal baryon profiles from E895/E917/SPS data (`nucl-ex/0111006`), tests longitudinal $\mu_B(\eta_s)$ gradients along the freeze-out hypersurface, and checks discrete $B_0 = 350$ canonical Fourier inversion beyond the SAM-3.0 saddle-point limit.
4. **Multi-EoS, multi-CEP, freeze-out, and energy-dependent afterburner sensitivity:** Directly evaluates the published 4D constant-entropy lattice EoS equations (`2610.20806`), extracts DSE $(R_{21}^B, R_{32}^B)$ from `2504.05099` Fig. 8, audits `2308.15508` Sets I–III, and evaluates full energy curves and prominences using the energy-dependent SMASH rescattering ratios of `2608.28299` alongside microscopic rapidity diffusion.

**Explicitly remaining open (NOT resolved by this semi-analytical framework):** Full 3+1D viscous hydrodynamic evolution coupled to a microscopic hadronic transport afterburner (SMASH/UrQMD) with realistic non-spherical collision geometry, gradual surface-inward Cooper–Frye particlization, dynamical light-nuclei coalescence, and simultaneous event-by-event $(B,Q,S)$ conservation—the primary dynamical outlook item of `arXiv:2608.28299` Sec. IV—remains open. Likewise, real-time non-equilibrium critical slowing down (Hydro+/Kibble–Zurek dynamics), direct publication of $R_{21}^B$ for fRG Sets II/III and strangeness-neutral $n_S=0$ fRG (`2603.13455`) susceptibilities, higher-statistics CE SMASH simulations across $3.9\text{--}7.7\text{ GeV}$, and nonperturbative QCD determination of whether a CEP or moat/inhomogeneous phase occurs above $\mu_B/T \approx 4.5$ remain open.

## Derivation

### Step 1: Proof of Theorem 1 (Exact Inhomogeneous Binomial–SAM-3.0 Cumulant-Transfer Formula)

Consider a freeze-out hypersurface $\Sigma$ of locally independent grand-canonical fluid elements $x \in \Sigma$ carrying total baryon number $B_{\mathrm{tot}} = \int_\Sigma dB(x)$ with mean $B_0 = \kappa_1^B$ and spatially uniform local susceptibility ratios $R_{n1}^B \equiv \chi_n^B/\chi_1^B$ (so $d\kappa_n^B(x) = w(x)\kappa_n^B$ with $\int_\Sigma w(x)\,dx = 1$). In the low-energy baryon-dominated regime ($N_{\bar B}/N_B \le 4.61\times 10^{-3}$ for $\sqrt{s_{NN}} \le 7.7\text{ GeV}$ and $1.33\times 10^{-4}$ at $4.9\text{ GeV}$), each baryon in cell $x$ independently passes proton identification (isospin randomization, resonance/hyperon feed-down, survival against light-nuclei binding) and detector kinematic cuts with probability $p(x) = q_p(x)\,f(x) \in [0, 1]$, giving conditional multiplicity $dN_p(x) \mid dB(x) \sim \mathrm{Bin}(dB(x), p(x))$.

The joint grand-canonical cumulant generating function (CGF) of $(N_p, B_{\mathrm{tot}})$ is the sum over cells:
$$G(t, \lambda) = \ln\big\langle e^{t N_p + \lambda B_{\mathrm{tot}}}\big\rangle_{\mathrm{gce}} = \int_\Sigma w(x)\, G_B\big(\lambda + \phi(t; p(x))\big)\,dx, \qquad \phi(t; p) = \ln(1 - p + p e^t),$$
where $G_B(u) = \sum_{n\ge 1} \kappa_n^B u^n / n!$ is the total baryon GCE CGF.

**Key simplification via canonical shift invariance:** At fixed total baryon number $B_{\mathrm{tot}} = B_0$, adding any deterministic multiple $-\bar p B_{\mathrm{tot}}$ to $N_p$ leaves all central cumulants of order $n \ge 2$ invariant:
$$\kappa_n^{\tilde N_p | B} = \kappa_n^{N_p | B} \quad (n \ge 2), \qquad \tilde N_p \equiv N_p - \bar p B_{\mathrm{tot}}, \quad \bar p \equiv \int_\Sigma w(x)\,p(x)\,dx.$$
The shifted joint GCE CGF is $\tilde G(t, \lambda) = \int_\Sigma w(x)\, G_B\big(\lambda + u_x(t)\big)\,dx$ with $u_x(t) = -\bar p t + \phi(t; p(x))$. Its derivatives at $t=0$ are $u_x'(0) = p(x) - \bar p \equiv \delta p(x)$ and $u_x^{(r)}(0) = c_r(p(x))$ for $r \ge 2$, where $c_2(p)=p(1-p)$, $c_3(p)=p(1-p)(1-2p)$, and $c_4(p)=p(1-p)(1-6p(1-p))$ are the Bernoulli cumulants. Because $\langle \delta p\rangle = \int_\Sigma w(x)\delta p(x)\,dx = 0$, the shifted covariance vanishes identically:
$$\kappa_{11}^{\tilde N_p B} = \int_\Sigma w(x)\,\delta p(x)\,\kappa_2^B\,dx = 0.$$
Substituting $\kappa_{11}^{\tilde N_p B} = 0$ into the general fourth-order SAM-3.0 formulas of Poberezhniuk et al. (`arXiv:2607.01783`, Sec. II.D) eliminates every term proportional to $\kappa_{11}$, leaving immediately:
$$\kappa_2^{p|B} = \kappa_{20}^{\tilde N_p}, \qquad \kappa_3^{p|B} = \kappa_{30}^{\tilde N_p}, \qquad \kappa_4^{p|B} = \kappa_{40}^{\tilde N_p} - 3\frac{(\kappa_{21}^{\tilde N_p B})^2}{\kappa_2^B}.$$
Applying Faà di Bruno's formula to $\int w(x) G_B(\lambda + u_x(t))\,dx$ yields:
$$\begin{aligned}
\kappa_{20}^{\tilde N_p} &= \mu_2^{(p)}\kappa_2^B + \langle c_2(p)\rangle \kappa_1^B, \qquad \kappa_{21}^{\tilde N_p B} = \mu_2^{(p)}\kappa_3^B + \langle c_2(p)\rangle \kappa_2^B,\\
\kappa_{30}^{\tilde N_p} &= \mu_3^{(p)}\kappa_3^B + 3\langle \delta p\, c_2(p)\rangle \kappa_2^B + \langle c_3(p)\rangle \kappa_1^B,\\
\kappa_{40}^{\tilde N_p} &= \mu_4^{(p)}\kappa_4^B + 6\langle \delta p^2 c_2(p)\rangle \kappa_3^B + \big(4\langle \delta p\, c_3(p)\rangle + 3\langle c_2(p)^2\rangle\big)\kappa_2^B + \langle c_4(p)\rangle \kappa_1^B,
\end{aligned}$$
where $\mu_k^{(p)} = \langle \delta p^k\rangle$. Substituting $p = \bar p + \delta p$ reduces every Bernoulli moment algebraically to polynomials in $(\bar p, \mu_2^{(p)}, \mu_3^{(p)}, \mu_4^{(p)})$:
$$\begin{aligned}
\langle c_2(p)\rangle &= \bar p\bar q - \mu_2^{(p)}, \qquad \langle \delta p\, c_2(p)\rangle = (1-2\bar p)\mu_2^{(p)} - \mu_3^{(p)},\\
\mathrm{Cov}(\delta p^2, c_2(p)) &= (1-2\bar p)\mu_3^{(p)} - \mu_4^{(p)} + (\mu_2^{(p)})^2, \qquad \mathrm{Var}(c_2(p)) = (1-2\bar p)^2\mu_2^{(p)} - 2(1-2\bar p)\mu_3^{(p)} + \mu_4^{(p)} - (\mu_2^{(p)})^2,\\
\langle c_3(p)\rangle &= c_3(\bar p) - 3(1-2\bar p)\mu_2^{(p)} + 2\mu_3^{(p)}, \qquad \langle \delta p\, c_3(p)\rangle = (1-6\bar p\bar q)\mu_2^{(p)} - 3(1-2\bar p)\mu_3^{(p)} + 2\mu_4^{(p)},\\
\langle c_4(p)\rangle &= c_4(\bar p) - (7-36\bar p\bar q)\mu_2^{(p)} + 12(1-2\bar p)\mu_3^{(p)} - 6\mu_4^{(p)}.
\end{aligned}$$
Expanding $\kappa_2^B = \hat\kappa_1^B + \hat\kappa_2^B$, $\kappa_3^B = \hat\kappa_1^B + 3\hat\kappa_2^B + \hat\kappa_3^B$, $\kappa_4^B = \hat\kappa_1^B + 7\hat\kappa_2^B + 6\hat\kappa_3^B + \hat\kappa_4^B$ and decomposing
$$3(\mu_2^{(p)})^2 \frac{(\kappa_3^B)^2}{\kappa_2^B} = 3(\mu_2^{(p)})^2\left[\kappa_1^B + 5\hat\kappa_2^B + 2\hat\kappa_3^B + \frac{(2\hat\kappa_2^B + \hat\kappa_3^B)^2}{\kappa_2^B}\right]$$
produces exact cancellation of all $\mu_2^{(p)}, \mu_3^{(p)}, \mu_4^{(p)}$ terms multiplying $\hat\kappa_1^B$, all $\mu_3^{(p)}, \mu_4^{(p)}, (\mu_2^{(p)})^2$ terms multiplying $\hat\kappa_2^B$, and all $\mu_4^{(p)}, (\mu_2^{(p)})^2$ terms multiplying $\hat\kappa_3^B$, proving Theorem 1 and its exact factorial-cumulant counterpart:
$$\hat C_2^{p,\mathrm{ce}} = -\bar p^2 B_0 + \mu_2^{(p)}\hat\kappa_2^B, \qquad \hat C_3^{p,\mathrm{ce}} = 2\bar p^3 B_0 - 6\bar p\mu_2^{(p)}\hat\kappa_2^B + \mu_3^{(p)}\hat\kappa_3^B,$$
$$\hat C_4^{p,\mathrm{ce}} = -6\bar p^4 B_0 + 36\bar p^2\mu_2^{(p)}\hat\kappa_2^B - 12\bar p\mu_3^{(p)}\hat\kappa_3^B + \mu_4^{(p)}\hat\kappa_4^B - 3(\mu_2^{(p)})^2\frac{(2\hat\kappa_2^B+\hat\kappa_3^B)^2}{\kappa_2^B}.$$
**Limiting checks (Check 1):** (i) Binary $p(x)\in\{0,1\}$ ($\mu_2=\alpha\beta$, $\mu_4=\alpha\beta(1-3\alpha\beta)$) recovers Vovchenko et al. SAM-1.0 $\bar R_{42}^B = (1-3\alpha\beta)R_{42}^B - 3\alpha\beta(R_{32}^B)^2$ to $2.2\times 10^{-15}$; (ii) constant $p(x)\equiv \bar p$ ($\mu_2=\mu_3=\mu_4=0$) recovers exact canonical binomial cumulants $1 - 6\bar p\bar q$ with zero EoS dependence (`2607.01783`, Sec. IV.C) to $2.2\times 10^{-16}$; (iii) convexity of $u \mapsto (u-\bar f)^{2m}$ on $[0, p_{p_T}]$ proves the Jensen bounds $0 \le G_2, G_4 \le 1$.

### Step 2: Antibaryon MaxEnt–SAM-3.0 and Finite-$B_0$ Discrete Canonical FFT Checks (Checks 2–3)

1. **Antibaryon corrections (Check 2):** Implementing the full two-species MaxEnt + Bell-polynomial + SAM-3.0 formalism of Pihan et al. (`2608.10238`, Supplemental Material Secs. I–II) with $N_{\bar B}/N_B = 1.33\times 10^{-4}$ ($4.9\text{ GeV}$) and $4.61\times 10^{-3}$ ($7.7\text{ GeV}$) reproduces Theorem 1 to $10^{-15}$ at $r=0$ and shifts $C_4/C_2$ by $+0.000061$ at $4.9\text{ GeV}$ and $+0.001536$ at $7.7\text{ GeV}$.
2. **Finite-$B_0$ canonical validation beyond saddle-point SAM-3.0 (Check 3):** Constructing a positive compound-Poisson cell distribution ($k\in\{1,2,5,10\}$, rates $a_k > 0$) matching all four fRG Set I susceptibilities at $4.9\text{ GeV}$ ($R_{21}^B=1.702, R_{32}^B=3.089, R_{42}^B=17.505$), we compute discrete canonical cumulants at fixed integer $B_0$ via Cauchy contour FFT on $|z|=1$. At $B_0 = 350$ (0–5% Au+Au), the finite-system shift is $-0.00388$ (FXT) and $-0.00225$ (Collider), scaling strictly as $\mathcal{O}(1/B_0)$ ($-0.45\%$).

### Step 3: Provenance & Direct Derivation of Every Susceptibility Input (Checks 4 & 7)

1. **fRG-LEFT Set I (`arXiv:2308.15508`, Fig. 10 `chi-GCE.pdf` & Fig. 2 `chi-CE.pdf` — Tier A):** All three $(R_{21}^B, R_{32}^B, R_{42}^B)$ energy curves along the Andronic, STAR Fit I, and STAR Fit II freeze-out trajectories (`arXiv:2101.06035`, Sec. IV.C) are extracted verbatim from the vector paths of `chi-GCE.pdf`. Applying SAM-1.0 ($\alpha = \max(0, 0.33(1-\sqrt{s_{NN}}/11.9))$) reproduces `chi-CE.pdf` across all three freeze-out curves to max deviation $0.053\text{--}0.139$ (Check 4). Across all three Set I curves near their peaks, the ratio $c_{21} \equiv (R_{21}^B-1)/(R_{32}^B-1)$ is tightly clustered: $0.338$ (Andronic), $0.332$ (STAR Fit I), and $0.356$ (STAR Fit II).
2. **4D Constant-Entropy Lattice EoS (`arXiv:2610.20806` + `2410.16206` + `2606.28282` + `2601.08823` — Tier A):** Directly evaluated from the published equations and $\mu=0$ parameterizations of `2610.20806` and its companion papers ($s(T_0)/T_0^3$ and $\chi_2^B(T_0)$ from `2410.16206` Supplemental Material Tables I–II with $m_B = 938/200 = 4.69$; $\chi_2^Q, \chi_2^S, \chi_{11}^{QS}$ from `2606.28282` Appendix A Tables III–V; isospin relations `2610.20806` Eqs. (18)–(19); QvdW-HRG low-$T$ anchor at $T_{\mathrm{low}}=80\text{ MeV}$ with $a=329\text{ MeV fm}^3, b=3.42\text{ fm}^3$ from `2601.08823`). Using the algebraically equivalent Cartesian form $Q(T_0;\vec\mu) = \sum_{i,j}\mu_i\mu_j\chi_2^{ij}(T_0)$ and solving $n_S = 0, n_Q/n_B = 0.4$ along both Andronic FO and Vovchenko FO (`1512.08025` Eqs. (3)–(4): $\mu_B = 1.477/(1+0.343\sqrt{s_{NN}})$, $T = 0.157 - 0.087\mu_B^2 - 0.092\mu_B^4\text{ GeV}$):
   - Reproduces the published pure-$\mu_B$ critical point `(140.94, 114.29, 602.07) MeV` vs `2610.20806` Table 1 `(140.9, 114.3, 602.1) MeV`.
   - Reproduces `2610.20806` Fig. 9 (`chi_ratios_freezeout.pdf`) at the $5.78\text{ GeV}$ Andronic $R_{42}^B$ peak: $\chi_2^B = 0.2778$ (Fig. 9: $0.276$), $R_{31}^B = 4.625$ (Fig. 9: $4.704$), $R_{42}^B = 19.87$ (Fig. 9: $19.96$), with directly evaluated $R_{21}^B = 1.364$, $R_{32}^B = 3.391$ (resolving the inconsistency in the prior submission's ungrounded $R_{21}=1.85$ row).
   - Evaluates the full energy curves for both Andronic FO (net-proton peak shifted to $6.00\text{ GeV}$, $R_{21}=1.569, R_{32}=3.065, R_{42}=6.77$) and Vovchenko FO (net-proton peak at $4.80\text{ GeV}$, $R_{21}=2.274, R_{32}=7.398, R_{42}=76.88$, replacing the prior submission's assumed `(3.0, 3.5, 50.0)` row).
3. **DSE-QCD (`arXiv:2504.05099` Fig. 8 `nBT3.pdf` & Fig. 16 `R42-Frz.pdf` + `arXiv:2603.09336` Table 1 & Fig. 3 — Tier A for $u\le 4.0$, Tier B for $u>4.0$):** Vector-extracting $n_B(T, u)/T^3$ for $u = \mu_B/T \in \{0.5, 1.0, \dots, 4.0\}$ from `2504.05099` Fig. 8 and fitting an odd $\sinh$-factored cubic spline $n_B(T, u)/T^3 = g(T, u)\sinh u$ (even $g(T,-u)=g(T,u)$) yields $(R_{21}^B, R_{32}^B)$ directly by thermodynamic differentiation strictly inside $u \le 4.0$. Independent validation (Check 7): reproduces `2603.09336` Fig. 4 $R_{12}^B$ to $\le 0.8\%$ (`0.9593` vs `0.952` at $(135, 300)\text{ MeV}$; `1.0829` vs `1.083` at $(145, 350)\text{ MeV}$) and predicts $R_{42}^B(5.58\text{ GeV}) = 2.008$ vs verbatim `2603.09336` Fig. 3 `1.920`. Combining these derived $(R_{21}^B, R_{32}^B)$ with verbatim published $R_{42}^B$ yields Tier A curves for Lower FO ($4.8\text{--}7.7\text{ GeV}$, all $u \le 4.0$), Upper FO ($s \ge 5.2\text{ GeV}$), and Andronic FO ($s \ge 6.0\text{ GeV}$). At the two peaks where $u > 4.0$ (Upper FO $4.79\text{ GeV}$, $u=4.24$; Andronic FO $5.28\text{ GeV}$, $u=4.36$), we avoid unvalidated extrapolation and report explicitly labeled Tier B parametric brackets on $(R_{21}^B, R_{32}^B)$ paired with verbatim published $R_{42}^B$.
4. **fRG-LEFT Sets II (`604 MeV`) & III (`704 MeV`) (`arXiv:2308.15508` Fig. 12 — Tier B):** Full CE curves $\bar R_{32}^B(\sqrt{s_{NN}})$ and $\bar R_{42}^B(\sqrt{s_{NN}})$ are extracted verbatim from `R32-sqrtS-CEP-CE.pdf` and `R42-sqrtS-CEP-CE.pdf` and inverted via SAM-1.0. Because `2308.15508` does **not** publish $R_{21}^B$ for Sets II/III (and `2603.13455` publishes no susceptibilities at its $n_S=0$ CEP $(92, 696)\text{ MeV}$, making Set III a CEP-location proxy), we explicitly impose the parametric assumption $R_{21}^B(s) = 1 + c_{21}(R_{32}^B(s) - 1)$ with central $c_{21} = 0.34$ (calibrated from Set I) and bracket $c_{21} \in [0.25, 0.45]$. We also audit the strict SAM-1.0 upper-bound tension ($\bar R_{42}^B/R_{42}^B \le 1 - 3\alpha\beta$) between Fig. 4/12 and Fig. 11 (`Set II`: $26.19/41.93 = 0.625 > 0.524$; `Set III`: $2.57/4.51 = 0.570 > 0.540$) and report both SAM-1.0-inverted Fig. 12 energy curves and Fig. 11 peak checks.

### Step 4: Experimental Anchors, Energy-Dependent SMASH Calibration, and SAM-2.0 Bias (Checks 5, 6, 8)

1. **Free-proton fraction $q_p(\sqrt{s_{NN}})$ (Check 5):** Solving PDG HRG + light nuclei ($d,t,{}^3\text{He},{}^4\text{He}$) under $n_S=0$ and $n_Q/n_B = 79/197$ matches NA49 `2007.02463` Table 1 at $8.8\text{ GeV}$ ($0.375$ vs $130/353 = 0.368$). STAR 3 GeV `2311.11020` (`table_for_dndy.tex`, $-0.5<y<0$) gives $21.11\%$ bound protons in $A\le 4$, yielding empirical $q_p(3.0\text{ GeV}) = 0.316$ and coalescence-anchored $q_p(4.9\text{ GeV}) = 0.370$.
2. **Boosted Cooper–Frye acceptance & SAM-2.0 bias (Check 6):** Using blast-wave radial flow $u_0$ (`2608.28299` Table 1) and longitudinal flow $\eta_{\max}/y_{\mathrm{beam}}$ (`nucl-ex/0111006` Table 1) gives $p_{p_T}=0.767$ at $4.9\text{ GeV}$ and brackets the 3+1D hydro HRG benchmark $0.257$ of `2607.26912` at $7.7\text{ GeV}$ ($0.300$ boxcar, $0.164$ Gaussian). Evaluating the SAM-2.0 approximation (`2607.26912` Sec. S.2) on the same $4.9\text{ GeV}$ profile yields a spurious upward bias of $+0.304$ (FXT) and $+0.282$ (Collider $q_p=0.5$).
3. **Energy-dependent SMASH rescattering audit (`arXiv:2608.28299`, Check 8):** Sub-pixel cap-center digitization of `GCE_C4_C2_as_energy_w_cut.png` and `CE_C4_C2_as_energy_w_cut.png` across all five energies $\{3.0, 3.9, 4.9, 7.2, 7.7\}\text{ GeV}$ yields $D_{\mathrm{GCE}} = \{0.893\pm0.109,\; 0.792\pm0.031,\; 0.672\pm0.027,\; 0.586\pm0.115,\; 1.008\pm0.217\}$. At $4.9\text{ GeV}$, $D_{\mathrm{CE}} = 0.664 \pm 0.061$ agrees closely with $D_{\mathrm{GCE}} = 0.672 \pm 0.027$ and is independently reproduced by microscopic hadronic rapidity diffusion $\sigma_{y,\mathrm{diff}} = 0.22$ ($0.797$ vs $0.800$ FXT; $0.468$ vs $0.457$ Collider). Away from $4.9\text{ GeV}$, CE rescattering cannot be summarized by $(C_4/C_2-1)$ ratios because $(C_4/C_2)_{\mathrm{init}} \approx 1$ at $3.9$ and $7.7\text{ GeV}$, yet its raw behavior—enhancing $3.9\text{ GeV}$ by $+35\%$ ($0.878\to 1.186$) while suppressing $4.9\text{ GeV}$ ($3.183\to 2.450$) and leaving $7.7\text{ GeV}$ invariant ($1.038\to 1.039$)—acts in the **same direction** as $D_{\mathrm{GCE}}(s)$, eroding peak prominence even further. All energy curves in Check 9 therefore drop universal $D_{\mathrm{had}}=0.67$ and evaluate freeze-out ($D=1$), piecewise-linear energy-dependent $D_{\mathrm{GCE}}(s)$ with 10,000-draw Monte Carlo uncertainty propagation, and independent rapidity diffusion ($\sigma_{y,\mathrm{diff}}=0.22$).

## Verification

Running `python3 -W error /workspace/submission/PC-008505/verify.py` (Python 3, stdlib + `numpy` + `scipy` only, zero warnings, exit code `0`, runtime `2.93 s`) produces the following verbatim stdout:

```text
====================================================================================
CHECK 1: EXACT THEOREM 1 vs FULL SAM-3.0, SAM-1.0, & BINOMIAL LIMIT
====================================================================================
  Max |Theorem 1 - full SAM-3.0| over 5 random 60-cell profiles: 4.385e-15
  Exact SAM-1.0 limit residual:                                  2.220e-15
  Exact uniform binomial cancellation residual:                  2.220e-16
  Exact factorial-cumulant collapse residual:                    8.327e-17

====================================================================================
CHECK 2: FULL BARYON-ANTIBARYON MAXENT + SAM-3.0 vs THEOREM 1
====================================================================================
  s=4.9 GeV (Nbar/N=1.33e-04): Theorem1=0.500093 | MaxEnt(r=0)=0.500093 | MaxEnt(r)=0.500154 | shift=+0.000061
  s=7.7 GeV (Nbar/N=4.61e-03): Theorem1=0.514403 | MaxEnt(r=0)=0.514403 | MaxEnt(r)=0.515939 | shift=+0.001536

====================================================================================
CHECK 3: DISCRETE FINITE-B0 CANONICAL FFT vs THEOREM 1 (s = 4.9 GeV)
====================================================================================
  STAR FXT (-0.5<y<0) | Theorem 1 (B0->inf): C4/C2 = 0.87181
    Discrete FFT B0= 100: C2/C1=0.98002, C3/C2=0.95587, C4/C2=0.85830 (shift=-0.01351)
    Discrete FFT B0= 350: C2/C1=0.98177, C3/C2=0.95935, C4/C2=0.86793 (shift=-0.00388)
    Discrete FFT B0=1400: C2/C1=0.98230, C3/C2=0.96040, C4/C2=0.87084 (shift=-0.00097)
  STAR Collider (|y|<0.5) | Theorem 1 (B0->inf): C4/C2 = 0.50736
    Discrete FFT B0= 100: C2/C1=0.92344, C3/C2=0.83211, C4/C2=0.49940 (shift=-0.00796)
    Discrete FFT B0= 350: C2/C1=0.92539, C3/C2=0.83535, C4/C2=0.50510 (shift=-0.00225)
    Discrete FFT B0=1400: C2/C1=0.92598, C3/C2=0.83633, C4/C2=0.50680 (shift=-0.00056)

====================================================================================
CHECK 4: arXiv:2308.15508 SAM-1.0 CONSISTENCY (ALL 3 FO CURVES) & FIG. 11 AUDIT
====================================================================================
  Set I Andronic   : max |SAM-1.0(chi-GCE) - chi-CE.pdf| = 0.119 | peak c21=(R21-1)/(R32-1) = 0.338
  Set I STAR Fit I : max |SAM-1.0(chi-GCE) - chi-CE.pdf| = 0.139 | peak c21=(R21-1)/(R32-1) = 0.332
  Set I STAR Fit II: max |SAM-1.0(chi-GCE) - chi-CE.pdf| = 0.053 | peak c21=(R21-1)/(R32-1) = 0.356
  SAM-1.0 upper-bound audit on arXiv:2308.15508 Fig. 4/12 (CE) vs Fig. 11 (GCE), Andronic:
    Set I  (643 MeV): CE= 4.74, Fig11-GCE=17.61, ratio=0.269 vs 1-3ab=0.536 -> CONSISTENT
    Set II (604 MeV): CE=26.19, Fig11-GCE=41.93, ratio=0.625 vs 1-3ab=0.524 -> EXCEEDS (1-3ab) UPPER BOUND!
    Set III(704 MeV): CE= 2.57, Fig11-GCE= 4.51, ratio=0.570 vs 1-3ab=0.540 -> EXCEEDS (1-3ab) UPPER BOUND!

====================================================================================
CHECK 5: HRG + LIGHT-NUCLEI q_p(sqrt(s_NN)) & STAR 3 GeV (arXiv:2311.11020)
====================================================================================
  STAR 3.0 GeV (-0.5<y<0): bound protons in A<=4 = 21.11%, empirical q_p = 0.316, sigma_y = 0.770
  s= 3.0 GeV (T= 72.9, muB=701.4): q_p(no-nuc)=0.442 | q_p(+nuc,exclW)=0.383 (+W:0.394) | bound_p=13.8% | Nbar/N=8.11e-09
  s= 4.9 GeV (T=113.6, muB=542.3): q_p(no-nuc)=0.416 | q_p(+nuc,exclW)=0.387 (+W:0.444) | bound_p= 7.7% | Nbar/N=1.33e-04
  s= 7.7 GeV (T=138.4, muB=406.4): q_p(no-nuc)=0.391 | q_p(+nuc,exclW)=0.378 (+W:0.469) | bound_p= 4.0% | Nbar/N=4.61e-03
  s= 8.8 GeV (T=143.1, muB=369.9): q_p(no-nuc)=0.386 | q_p(+nuc,exclW)=0.375 (+W:0.475) | bound_p= 3.3% | Nbar/N=8.88e-03
  s=17.3 GeV (T=154.7, muB=218.6): q_p(no-nuc)=0.366 | q_p(+nuc,exclW)=0.362 (+W:0.491) | bound_p= 1.4% | Nbar/N=7.65e-02

====================================================================================
CHECK 6: 7.7 GeV HYDRO BENCHMARK & SAM-2.0 vs FULL SAM-3.0 BIAS
====================================================================================
  7.7 GeV HRG benchmark (q=0.50, boxcar  ): C4/C2=0.300 [cf. 2607.26912 3+1D hydro: 0.257]
  7.7 GeV HRG benchmark (q=0.50, gaussian): C4/C2=0.164 [cf. 2607.26912 3+1D hydro: 0.257]
  SAM-2.0 bias at 4.9 GeV FXT        : SAM-3.0=0.872, SAM-2.0=1.176, spurious bias=+0.304
  SAM-2.0 bias at 4.9 GeV Col(q=0.5) : SAM-3.0=0.314, SAM-2.0=0.596, spurious bias=+0.282
  SAM-2.0 bias at 7.7 GeV Col(q=0.5) : SAM-3.0=0.360, SAM-2.0=0.403, spurious bias=+0.043

====================================================================================
CHECK 7: DIRECT 4D-EoS EVALUATION (2610.20806) & DSE nBT3 SPLINE VALIDATION
====================================================================================
  4D-EoS pure-muB CP: (T0, Tc, muBc) = (140.94, 114.29, 602.07) MeV [Table 1: (140.9, 114.3, 602.1)]
  4D-EoS Andronic 5.78 GeV: chi2B=0.2778 (Fig9: 0.276), R21=1.364, R32=3.391, R31=4.625 (Fig9: 4.704), R42=19.87 (Fig9: 19.96)
  DSE nBT3 spline vs 2603.09336 Fig. 4: (135,300) R12=0.9593 [pub 0.952] | (145,350) R12=1.0829 [pub 1.083]
  DSE Lower FO 5.58 GeV (u=3.47): derived R21=1.132, R32=1.278, R42_spl=2.008 [pub R42Freezeout: 1.920]

====================================================================================
CHECK 8: WATERFALL AT 4.9 GeV & ENERGY-DEPENDENT SMASH AUDIT (arXiv:2608.28299)
====================================================================================
  arXiv:2608.28299 SMASH energy-dependent rescattering factors (GCE & CE, 3.0-7.7 GeV):
    s=3.0 GeV | GCE: 2.328->2.186 (D_GCE=0.893+/-0.109) | CE: 0.405->0.364 (fin/init=0.899)
    s=3.9 GeV | GCE: 6.013->4.969 (D_GCE=0.792+/-0.031) | CE: 0.878->1.186 (fin/init=1.351)
    s=4.9 GeV | GCE: 8.830->6.258 (D_GCE=0.672+/-0.027) | CE: 3.183->2.450 (D_CE=0.664)
    s=7.2 GeV | GCE: 2.408->1.825 (D_GCE=0.586+/-0.115) | CE: 1.127->1.044 (fin/init=0.926)
    s=7.7 GeV | GCE: 1.762->1.768 (D_GCE=1.008+/-0.217) | CE: 1.038->1.039 (fin/init=1.001)
  STAR FXT (-0.5<y<0): p_pT=0.767, aV=0.216, pbar=0.061, G2=0.280, G4=0.050, T4=0.0008
    Stage 0(GCE)=17.50 -> St1b(SAM1)=3.76 -> St2c(Sharp UB)=1.662 -> St3(CF+SAM3)=0.872 -> St4a(SMASH D=0.672)=0.800 | St4b(diff)=0.797
    Excess decomp: tot=+0.217 = 2b(+0.190) + 3b(+0.027) + 4b(+0.005) + brake(-0.005) | rh4_cross=428.7 vs 11.0
  STAR Collider (|y|<0.5): p_pT=0.767, aV=0.432, pbar=0.123, G2=0.432, G4=0.256, T4=0.0016
    Stage 0(GCE)=17.50 -> St1b(SAM1)=-2.41 -> St2c(Sharp UB)=0.698 -> St3(CF+SAM3)=0.507 -> St4a(SMASH D=0.672)=0.457 | St4b(diff)=0.468
    Excess decomp: tot=+0.153 = 2b(+0.146) + 3b(+0.011) + 4b(+0.010) + brake(-0.014) | rh4_cross=154.6 vs 11.0

====================================================================================
CHECK 9: MULTI-EOS & MULTI-CEP FULL ENERGY CURVES & ENERGY-DEPENDENT PROMINENCES
====================================================================================

  [TIER A] fRG Set I (arXiv:2308.15508 Fig. 10; ZERO assumed susceptibilities):
    SetI Andronic    [FXT] | FO: pk=(5.20,0.885, P=+0.087) | SMASH D_GCE(s): pk=(5.20,0.810, v3.9=0.769, v7.2=0.755, v7.7=0.775, P77=+0.035 [MC:+0.032+/-0.013, Pr>0=98.2%], P72=+0.041) | Diff: pk=(5.50,0.811, P=+0.053)
    SetI Andronic    [COL] | FO: pk=(6.00,0.547, P=+0.032) | SMASH D_GCE(s): pk=(6.00,0.492, v3.9=0.427, v7.2=0.489, v7.7=0.515, P77=-0.023 [MC:-0.023+/-0.016, Pr>0= 6.8%], P72=+0.004) | Diff: pk=(6.00,0.510, P=+0.008)
    SetI STAR Fit I  [FXT] | FO: pk=(5.20,0.919, P=+0.111) | SMASH D_GCE(s): pk=(5.20,0.833, v3.9=0.776, v7.2=0.743, v7.7=0.749, P77=+0.056 [MC:+0.056+/-0.009, Pr>0=100.0%], P72=+0.056) | Diff: pk=(5.20,0.833, P=+0.077)
    SetI STAR Fit I  [COL] | FO: pk=(5.50,0.566, P=+0.077) | SMASH D_GCE(s): pk=(5.50,0.501, v3.9=0.431, v7.2=0.477, v7.7=0.489, P77=+0.012 [MC:+0.012+/-0.010, Pr>0=87.7%], P72=+0.024) | Diff: pk=(5.50,0.519, P=+0.035)
    SetI STAR Fit II [FXT] | FO: pk=(6.00,0.809, P=+0.021) | SMASH D_GCE(s): pk=(6.00,0.762, v3.9=0.716, v7.2=0.759, v7.7=0.789, P77=-0.027 [MC:-0.028+/-0.019, Pr>0= 6.0%], P72=+0.003) | Diff: pk=(6.00,0.770, P=+0.003)
    SetI STAR Fit II [COL] | FO: pk=(6.00,0.510, P=-0.019) | SMASH D_GCE(s): pk=(6.00,0.469, v3.9=0.395, v7.2=0.493, v7.7=0.529, P77=-0.060 [MC:-0.061+/-0.018, Pr>0= 0.0%], P72=-0.024) | Diff: pk=(6.00,0.483, P=-0.029)

  [TIER A] 4D-EoS (directly from arXiv:2610.20806 equations; ZERO assumed susceptibilities):
    4D-EoS Andronic FO  [FXT] | pk=6.00 GeV (R21=1.569,R32=3.065,R42=6.77) | FO=0.879 (P=+0.188) | SMASH=0.806 (v3.9=0.657, v7.7=0.691, P77=+0.115 [MC:+0.116+/-0.012, Pr>0=100.0%], P72=+0.097) | Diff=0.815 (P=+0.116)
      -> at GCE R42 peak 5.78 GeV (R21=1.364,R32=3.391,R42=19.87): FO=0.824, SMASH=0.770
    4D-EoS Andronic FO  [COL] | pk=6.00 GeV (R21=1.569,R32=3.065,R42=6.77) | FO=0.551 (P=+0.118) | SMASH=0.495 (v3.9=0.356, v7.7=0.433, P77=+0.062 [MC:+0.063+/-0.010, Pr>0=100.0%], P72=+0.050) | Diff=0.516 (P=+0.076)
      -> at GCE R42 peak 5.78 GeV (R21=1.364,R32=3.391,R42=19.87): FO=0.504, SMASH=0.463
    4D-EoS Vovchenko FO [FXT] | pk=4.80 GeV (R21=2.274,R32=7.398,R42=76.88) | FO=1.068 (P=+0.398) | SMASH=0.936 (v3.9=0.642, v7.7=0.669, P77=+0.267 [MC:+0.268+/-0.014, Pr>0=100.0%], P72=+0.251) | Diff=0.908 (P=+0.226)
    4D-EoS Vovchenko FO [COL] | pk=4.80 GeV (R21=2.274,R32=7.398,R42=76.88) | FO=0.558 (P=+0.145) | SMASH=0.492 (v3.9=0.338, v7.7=0.412, P77=+0.080 [MC:+0.081+/-0.011, Pr>0=100.0%], P72=+0.069) | Diff=0.505 (P=+0.081)

  [TIER A] DSE-QCD (2504.05099 nBT3 + 2603.09336/2504.05099 R42, strictly u <= 4.0):
    DSE Lower FO [FXT] (4.8->5.58->7.7 GeV, no peak): FO 0.694->0.712->0.728 | SMASH 0.681->0.698->0.728 (strictly monotonic) | Diff 0.684->0.701->0.724
    DSE Lower FO [COL] (4.8->5.58->7.7 GeV, no peak): FO 0.384->0.418->0.470 | SMASH 0.374->0.406->0.470 (strictly monotonic) | Diff 0.381->0.412->0.468
    DSE Upper FO [FXT] (Tier A s>=5.2 GeV, u<=4.0): 5.2:FO=0.722/SM=0.702, 6.0:FO=0.716/SM=0.703, 7.7:FO=0.715/SM=0.715
    DSE Upper FO [COL] (Tier A s>=5.2 GeV, u<=4.0): 5.2:FO=0.417/SM=0.401, 6.0:FO=0.431/SM=0.419, 7.7:FO=0.457/SM=0.457
    DSE Andr  FO [FXT] (Tier A s>=6.0 GeV, u<=4.0): 6.0:FO=0.742/SM=0.720, 7.2:FO=0.709/SM=0.707, 7.7:FO=0.698/SM=0.698
    DSE Andr  FO [COL] (Tier A s>=6.0 GeV, u<=4.0): 6.0:FO=0.453/SM=0.433, 7.2:FO=0.445/SM=0.443, 7.7:FO=0.440/SM=0.440

  [TIER B: EXPLICIT PARAMETRIC R21 ASSUMPTION + BRACKET] fRG Sets II/III & DSE u>4.0 Peaks:
    fRG Set II  [FXT] (ASSUMED c21=0.34 [0.25..0.45]): FO pk=5.00 GeV: 1.215 [1.096..1.352] (P=+0.311 [+0.249..+0.381]) | SMASH pk=5.00 GeV: 1.030 [0.951..1.122] (P=+0.178 [+0.144..+0.216])
    fRG Set II  [COL] (ASSUMED c21=0.34 [0.25..0.45]): FO pk=5.20 GeV: 0.758 [0.671..0.856] (P=+0.231 [+0.161..+0.299]) | SMASH pk=5.20 GeV: 0.626 [0.569..0.691] (P=+0.099 [+0.059..+0.143])
    fRG Set III [FXT] (ASSUMED c21=0.34 [0.25..0.45]): FO pk=6.00 GeV: 0.786 [0.762..0.815] (P=+0.033 [+0.018..+0.051]) | SMASH pk=6.00 GeV: 0.747 [0.732..0.765] (P=-0.007 [-0.012..+0.000])
    fRG Set III [COL] (ASSUMED c21=0.34 [0.25..0.45]): FO pk=6.00 GeV: 0.490 [0.469..0.515] (P=-0.005 [-0.017..+0.009]) | SMASH pk=6.00 GeV: 0.457 [0.443..0.472] (P=-0.039 [-0.043..-0.034])
    Set II  (Fig11 R42=41.93) [c21=0.34, R21=2.62, R32=5.76]: FXT FO=1.150/SM=0.995 | COL FO=0.639/SM=0.551
    Set III (Fig11 R42= 4.51) [c21=0.34, R21=1.37, R32=2.08]: FXT FO=0.772/SM=0.735 | COL FO=0.446/SM=0.419
    DSE Upper FO peak (4.79, pub R42=4.26) [FXT] ASSUMED R21 in [1.20,1.45]: FO=0.707..0.774, SMASH=0.690..0.736 (vs 7.7 GeV SMASH=0.715)
    DSE Upper FO peak (4.79, pub R42=4.26) [COL] ASSUMED R21 in [1.20,1.45]: FO=0.395..0.441, SMASH=0.381..0.413 (vs 7.7 GeV SMASH=0.457)
    DSE Andr  FO peak (5.28, pub R42=5.45) [FXT] ASSUMED R21 in [1.20,1.50]: FO=0.726..0.819, SMASH=0.705..0.766 (vs 7.7 GeV SMASH=0.698)
    DSE Andr  FO peak (5.28, pub R42=5.45) [COL] ASSUMED R21 in [1.20,1.50]: FO=0.425..0.490, SMASH=0.407..0.450 (vs 7.7 GeV SMASH=0.440)

  Inhomogeneous mu_B(eta_s) hypersurface robustness at 4.9 GeV (fRG Set I Andronic, FO):
    dmu=  +0 MeV: FXT=0.872, COL=0.507
    dmu= +60 MeV: FXT=0.867, COL=0.504
    dmu=+100 MeV: FXT=0.860, COL=0.499

====================================================================================
CHECK 10: AUDITED SENSITIVITY BUDGET (TOTAL C4/C2 & CRITICAL EXCESS)
====================================================================================
  [FXT] Baseline (fRG Set I Andronic, 4.9 GeV, D_GCE(4.9)=0.672): C4/C2=0.800, excess=+0.146
    [Tier B] CEP 604<->704 (c21=0.34)    | C4/C2: [0.747, 1.030] (span 0.283) | excess: [+0.066, +0.371] (span 0.305)
    [Tier A] All Tier A EoS/FO envelope  | C4/C2: [0.698, 0.936] (span 0.239) | excess: [+0.026, +0.284] (span 0.258)
    [Tier A] Freeze-out (FitI<->FitII)   | C4/C2: [0.762, 0.833] (span 0.071) | excess: [+0.081, +0.169] (span 0.087)
    [Tier A] Proton q_p (0.350<->0.444)  | C4/C2: [0.759, 0.812] (span 0.053) | excess: [+0.140, +0.168] (span 0.028)
    [Tier A] Width eta_max +/-15%        | C4/C2: [0.717, 0.875] (span 0.158) | excess: [+0.114, +0.177] (span 0.063)
    [Tier A] Profile (2G <-> Gauss)      | C4/C2: [0.717, 0.867] (span 0.149) | excess: [+0.118, +0.174] (span 0.055)
    [Tier A] Afterburner (D=1 <-> 0.50)  | C4/C2: [0.763, 0.872] (span 0.109) | excess: [+0.109, +0.217] (span 0.109)
    [Tier A] Thermal smear (Sharp<->CF)  | C4/C2: [0.800, 1.331] (span 0.530) | excess: [+0.146, +0.676] (span 0.530)
  [COL] Baseline (fRG Set I Andronic, 4.9 GeV, D_GCE(4.9)=0.672): C4/C2=0.457, excess=+0.103
    [Tier B] CEP 604<->704 (c21=0.34)    | C4/C2: [0.457, 0.626] (span 0.170) | excess: [+0.057, +0.256] (span 0.199)
    [Tier A] All Tier A EoS/FO envelope  | C4/C2: [0.406, 0.501] (span 0.096) | excess: [+0.022, +0.141] (span 0.120)
    [Tier A] Freeze-out (FitI<->FitII)   | C4/C2: [0.469, 0.501] (span 0.032) | excess: [+0.069, +0.120] (span 0.050)
    [Tier A] Proton q_p (0.350<->0.444)  | C4/C2: [0.349, 0.486] (span 0.138) | excess: [+0.102, +0.102] (span 0.000)
    [Tier A] Width eta_max +/-15%        | C4/C2: [0.327, 0.581] (span 0.255) | excess: [+0.060, +0.152] (span 0.092)
    [Tier A] Profile (2G <-> Gauss)      | C4/C2: [0.321, 0.563] (span 0.243) | excess: [+0.061, +0.143] (span 0.082)
    [Tier A] Afterburner (D=1 <-> 0.50)  | C4/C2: [0.431, 0.507] (span 0.076) | excess: [+0.076, +0.153] (span 0.076)
    [Tier A] Thermal smear (Sharp<->CF)  | C4/C2: [0.457, 0.585] (span 0.128) | excess: [+0.103, +0.231] (span 0.128)

====================================================================================
CHECK 11: ACCEPTANCE OPTIMIZATION & EXACT 2-BODY CANCELLATION ZERO p_*
====================================================================================
  Exact 2-body cancellation zero: p_* = (1 - 1/sqrt(5))/2 = 0.276393 (1 - 5 p_* q_* = 0.00e+00)
  FXT -0.3<y<0, pT>0.4           | pbar=0.037 | base=+0.787 | FO=+0.951 | excess=+0.164 | SMASH=+0.897
  FXT -0.5<y<0, pT>0.4 [STAR]    | pbar=0.061 | base=+0.655 | FO=+0.872 | excess=+0.217 | SMASH=+0.800
  FXT -0.7<y<0, pT>0.4 [OPT]     | pbar=0.085 | base=+0.533 | FO=+0.755 | excess=+0.223 | SMASH=+0.682
  FXT -0.5<y<0, pT>0.2           | pbar=0.074 | base=+0.588 | FO=+0.827 | excess=+0.239 | SMASH=+0.748
  FXT -0.5<y<0, p+d+t+He         | pbar=0.067 | base=+0.624 | FO=+0.857 | excess=+0.233 | SMASH=+0.781
  Col |y|<0.35, pT>0.4 [OPT]     | pbar=0.086 | base=+0.528 | FO=+0.744 | excess=+0.216 | SMASH=+0.674
  Col |y|<0.5,  pT>0.4 [STAR]    | pbar=0.123 | base=+0.354 | FO=+0.507 | excess=+0.153 | SMASH=+0.457
  Col |y|<0.7,  pT>0.4           | pbar=0.170 | base=+0.152 | FO=+0.207 | excess=+0.055 | SMASH=+0.189
  Col |y|<0.9,  pT>0.4           | pbar=0.214 | base=-0.009 | FO=-0.001 | excess=+0.008 | SMASH=-0.003

====================================================================================
ALL 11 VERIFICATION CHECKS PASSED SUCCESSFULLY in 2.93 s.
====================================================================================
```

## Sources

All 20 sources below were downloaded and verified directly from arXiv LaTeX sources, PDF figures, and PNG plots:

1. Fischer, C. S., & Pawlowski, J. M. (2026). *Phase structure of strong interaction matter from Functional QCD*. <https://arxiv.org/abs/2606.03703> (Sec. 3.2–3.3: CEP range, strangeness neutrality, open peak-height questions).
2. Fu, W.-j., Luo, X., Pawlowski, J. M., Rennecke, F., & Yin, S. (2025). *Ripples of the QCD Critical Point*, Phys. Rev. D 111, L031502. <https://arxiv.org/abs/2308.15508> (Figs. 2, 4, 10–12, `chi-CE.pdf`, `chi-GCE.pdf`, `R32-sqrtS-CEP-CE.pdf`, `R42-sqrtS-CEP-CE.pdf`, `muBpeak-muBCEP-GCE.pdf`: fRG-LEFT GCE/CE susceptibilities, CEP Sets I–III, SAM-1.0 $\alpha(\sqrt{s_{NN}})$).
3. Lin, Q., Yin, S., Li, J., Elfner, H., Rennecke, F., Pang, L.-G., & Pawlowski, J. M. (2026). *Hadronic rescattering effects on net-proton cumulants from functional renormalization group calculations*. <https://arxiv.org/abs/2608.28299> (Table 1, Figs. 2 & 6 `GCE/CE_C4_C2_as_energy_w_cut.png`, Sec. IV: SMASH spherical cascade at $3.0\text{--}7.7\text{ GeV}$ and open dynamical/systematic items).
4. Lu, Y., Fischer, C. S., Gao, F., Liu, Y.-x., & Pawlowski, J. M. (2026). *Extracting freeze-out conditions in beam energy scan via functional QCD*. <https://arxiv.org/abs/2603.09336> (Table 1, Figs. 3–4 `R42Freezeout_main.pdf`, `C1C2-compare.pdf`, `C3C1-compare.pdf`: DSE freeze-out band and GCE kurtosis).
5. Lu, Y., Gao, F., Liu, Y.-x., & Pawlowski, J. M. (2025). *Finite density signatures of confining and chiral dynamics in QCD thermodynamics and fluctuations of conserved charges*. <https://arxiv.org/abs/2504.05099> (Eq. (7), Fig. 8 `nBT3.pdf`, Fig. 16 `R42-Frz.pdf`: DSE CEP $(103, 660)\text{ MeV}$, $n_B/T^3$, and Andronic FO $R_{42}^B$).
6. Gyure, T., Shah, H., Formaggio, L., Di Clemente, F., Hippert, M., Ratti, C., & Vovchenko, V. (2026). *Four-dimensional QCD equation of state with a critical surface from contours of constant entropy density*. <https://arxiv.org/abs/2610.20806> (Eqs. (15)–(23), Table 1, Fig. 9 `chi_ratios_freezeout.pdf`: 4D HIC CEP and baryon susceptibilities along Andronic and Vovchenko freeze-out).
7. Shah, H., Hippert, M., Noronha, J., Ratti, C., & Vovchenko, V. (2024). *Locating the QCD critical point through contours of constant entropy density*. <https://arxiv.org/abs/2410.16206> (Supplemental Material Tables I–II: $\mu=0$ lattice parameterizations of $s/T^3$ and $\chi_2^B$).
8. Shah, H., Hippert, M., Noronha, J., Ratti, C., & Vovchenko, V. (2026). *Lattice-based equation of state with a critical point from constant entropy contours and its comparison to effective QCD approaches*. <https://arxiv.org/abs/2601.08823> (QvdW-HRG $T_{\mathrm{low}}=80\text{ MeV}$ anchor parameters $a=329\text{ MeV fm}^3$, $b=3.42\text{ fm}^3$).
9. Shah, H., Gyure, T., Leon, A., Di Clemente, F., Hippert, M., Ratti, C., & Vovchenko, V. (2026). *QCD critical surface from constant entropy contours*. <https://arxiv.org/abs/2606.28282> (Appendix A Tables III–V: $\mu=0$ parameterizations of $\chi_2^Q, \chi_2^S, \chi_{11}^{QS}$).
10. Vovchenko, V., Begun, V. V., & Gorenstein, M. I. (2016). *Hadron multiplicities and chemical freeze-out conditions in proton-proton and nucleus-nucleus collisions*, Phys. Rev. C 93, 064906. <https://arxiv.org/abs/1512.08025> (Eqs. (3)–(4): Vovchenko freeze-out curve used in `2610.20806` Fig. 9).
11. Fu, W.-j., Huang, C., Pawlowski, J. M., Rennecke, F., Wen, R., & Yin, S. (2026). *Strangeness neutrality and the QCD phase diagram*. <https://arxiv.org/abs/2603.13455> (fRG $n_S=0$ CEP at $(92, 696)\text{ MeV}$; no published baryon susceptibilities).
12. Poberezhniuk, R., Kuznietsov, V. A., Pihan, G., & Vovchenko, V. (2026). *Subensemble Acceptance Method 3.0: General Corrections to Cumulants from Exact Conservation Constraints*. <https://arxiv.org/abs/2607.01783> (Sec. II.D, Sec. IV.C: general SAM-3.0 formulas and binomial acceptance limit).
13. Zhao, R.-z., Yin, S., Wu, S., Du, L., Luo, X., & Fu, W.-j. (2026). *Critical net-proton number fluctuations with hydrodynamics*. <https://arxiv.org/abs/2607.26912> (Fig. 2 `c42.pdf`, Supplemental Material Sec. S.2: 3+1D MUSIC hydro + fRG at $7.7\text{ GeV}$ using SAM-2.0; HRG baseline $0.2570$).
14. Pihan, G., Poberezhniuk, R., Kuznietsov, V. A., & Vovchenko, V. (2026). *Extraction of baryon number susceptibilities at finite density from heavy-ion collisions*. <https://arxiv.org/abs/2608.10238> (Supplemental Material Secs. I–II: MaxEnt + Bell + SAM-3.0 antibaryon framework).
15. Braun-Munzinger, P., Friman, B., Redlich, K., Rustamov, A., & Stachel, J. (2021). *Relativistic nuclear collisions: Establishing a non-critical baseline for fluctuation measurements*, Nucl. Phys. A 1008, 122141. <https://arxiv.org/abs/2007.02463> (Table 1: NA49 $\langle N_p\rangle/\langle N_B\rangle = 130/353 = 0.368$ at $8.8\text{ GeV}$).
16. Fu, W.-j., Luo, X., Pawlowski, J. M., Rennecke, F., Wen, R., & Yin, S. (2021). *Hyper-order baryon number fluctuations at finite temperature and density*, Phys. Rev. D 104, 094047. <https://arxiv.org/abs/2101.06035> (Sec. IV.C: Andronic freeze-out parameterization and STAR Fit I / Fit II).
17. STAR Collaboration (2024). *Production of Protons and Light Nuclei in Au+Au Collisions at $\sqrt{s_{\mathrm{NN}}} = 3$ GeV with the STAR Detector*, Phys. Rev. C 110, 054911. <https://arxiv.org/abs/2311.11020> (`table_for_dndy.tex`: 0–10% Au+Au $p, d, t, {}^3\text{He}, {}^4\text{He}$ $dN/dy$).
18. STAR Collaboration (2025). *Precision Measurement of (Net-)proton Number Fluctuations in Au+Au Collisions at RHIC*, Phys. Rev. Lett. 135, 142301. <https://arxiv.org/abs/2504.00817> (Fig. 3(c): BES-II collider $7.7\text{--}27\text{ GeV}$ net-proton $C_4/C_2$).
19. Huang, Y., for the STAR Collaboration (2026). *An Overview of Recent Fluctuation Studies at STAR*. <https://arxiv.org/abs/2612.12520> (Fig. 5 `fig/pro_fxt_left.pdf`: STAR FXT $3.0\text{--}3.9\text{ GeV}$ proton $C_4/C_2$ and UrQMD comparison).
20. E895 Collaboration, Klay, J. L., et al. (2002). *Longitudinal Flow of Protons from 2–8 AGeV Central Au+Au Collisions*, Phys. Rev. Lett. 88, 102301. <https://arxiv.org/abs/nucl-ex/0111006> (Table 1: $\eta_{\max}$ at $2\text{--}10.8\,A\text{GeV}$ and $158\,A\text{GeV}$).

## Comparison with known results

- **Prior Physics Commons submission (issue `#15172`):** This revised submission addresses all three review requests on issue `#15172` (detailed with before/after numbers in `CHANGES.md`): (1) every susceptibility triple now has explicit primary-source derivation or direct evaluation from the published `2610.20806` equations (Tier A), or an explicitly labeled parametric $R_{21}^B$ assumption with sensitivity brackets (Tier B), resolving the inconsistent 4D-EoS rows and replacing the ungrounded Vovchenko triple; (2) universal $D_{\mathrm{had}} = 0.67$ is replaced throughout all energy curves by the energy-dependent SMASH $D_{\mathrm{GCE}}(\sqrt{s_{NN}})$ ratios of `arXiv:2608.28299` (with MC error propagation and independent rapidity diffusion), flipping fRG Set I Andronic Collider ($\mathcal{P}_{3.9,7.7} = -0.023$, MC $-0.023\pm 0.016$) and STAR Fit II FXT ($-0.027$, MC $-0.028\pm 0.019$) prominences negative; and (3) all local-maximum survival/absence claims are strictly backed by computed energy curves in `verify.py`, and the scope statement accurately separates semi-analytically quantified effects from the open 3+1D viscous hydro+SMASH realistic-geometry problem.
- **Comparison with Fu et al. (`2308.15508`), Lu et al. (`2504.05099`, `2603.09336`), and Gyure et al. (`2610.20806`):** All compute equilibrium net-baryon kurtosis peaks of $1.9\text{--}80$ (GCE) or $2.6\text{--}26$ (SAM-1.0 CE) near $\sqrt{s_{NN}} \approx 4.8\text{--}6.0\text{ GeV}$ without baryon-to-proton conversion, experimental $(y, p_T)$ cuts, or thermal rapidity smearing. Theorem 1 demonstrates that realistic proton projection ($q_p \approx 0.37$), $p_T$ acceptance ($p_{p_T} \approx 0.77$), and Cooper–Frye thermal smearing ($G_4 = 0.050$ FXT, $0.256$ Collider) attenuate the fourth-cumulant transfer coefficient by $\sim 10^3$ ($\mathcal{T}_4 = 0.0008\text{--}0.0016$), shifting the surviving excess to two-body ($\hat r_2$) dominance, moving the 4D-EoS Andronic net-proton peak from $5.78\text{ GeV}$ to $6.00\text{ GeV}$, and compressing Tier A final SMASH values to $0.698\text{--}0.936$ (FXT) and $0.406\text{--}0.501$ (Collider).
- **Comparison with Lin et al. (`2608.28299`, SMASH spherical afterburner):** Lin et al. found a final CE peak of $C_4/C_2 = 2.450 \pm 0.112$ at $4.9\text{ GeV}$ using $C_n^p \equiv C_n^B$ ($q_p = 1$), SAM-1.0 ($\alpha = 0.19$), and a spherical momentum cut $0.4 < p < 2.0\text{ GeV}/c$. Extracting their energy-dependent GCE damping $D_{\mathrm{GCE}}(\sqrt{s_{NN}})$ (and noting that CE rescattering similarly enhances $3.9\text{ GeV}$ while damping $4.9\text{ GeV}$) shows that differential rescattering further erodes topological peak prominence relative to $3.9$ and $7.7\text{ GeV}$, leaving full 3+1D hydro+SMASH evolution with realistic non-spherical geometry as the essential next dynamical step.
- **Comparison with Zhao et al. (`2607.26912`), Pihan et al. (`2608.10238`), and STAR BES-II / FXT data (`2504.00817`, `2612.12520`):** Our Cooper–Frye + SAM-3.0 baseline brackets the 3+1D MUSIC hydrodynamic HRG value $0.2570$ (`2607.26912`) at $7.7\text{ GeV}$, extends SAM-3.0 into the $3.0\text{--}7.7\text{ GeV}$ peak region, quantifies a $+0.28\text{--}0.30$ spurious upward bias in SAM-2.0 at $4.9\text{ GeV}$, and sits consistently near STAR BES-II Collider $7.7\text{ GeV}$ ($C_4/C_2 \approx 0.41 \pm 0.25$, `2504.00817`) while explaining why STAR FXT measurements at $3.0\text{--}3.9\text{ GeV}$ (`2612.12520`, rising from $\sim -0.85$ to $\sim +0.21$, compatible with UrQMD) lie far below unprojected fRG curves ($2.2$ at $3.9\text{ GeV}$).
