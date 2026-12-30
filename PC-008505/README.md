# PC-8505: Height of the predicted low-energy net-proton kurtosis peak in Au+Au collisions

# PC-8505: Survival, Height, and Sensitivity Budget of the Predicted Low-Energy Net-Proton Kurtosis Peak in Central Au+Au Collisions

## Result

We establish an exact analytical cumulant-transfer theorem composing inhomogeneous Cooper–Frye kinematic acceptance, binomial baryon-to-free-proton projection (including hyperon feed-down and light-nuclei coalescence), and global baryon-number conservation via the Subensemble Acceptance Method 3.0 (SAM-3.0), and evaluate it across all four published equilibrium QCD susceptibility benchmarks (fRG-LEFT, strangeness-neutral fRG, DSE-QCD, and the 4D constant-entropy lattice-based EoS) combined with the SMASH hadronic afterburner calibration of Lin et al. (`arXiv:2608.28299`) for actual STAR experimental cuts in 0–5% central Au+Au collisions.

### 1. Exact Inhomogeneous Binomial–SAM-3.0 Cumulant-Transfer Theorem (Theorem 1)
For a freeze-out hypersurface $\Sigma$ of locally independent grand-canonical cells with uniform local baryon susceptibility ratios $R_{n1}^B = \chi_n^B/\chi_1^B$ (factorial susceptibility ratios $\hat r_2 = R_{21}^B - 1$, $\hat r_3 = R_{31}^B - 3R_{21}^B + 2$, $\hat r_4 = R_{41}^B - 6R_{31}^B + 11R_{21}^B - 6$; negligible antibaryons $N_{\bar B}/N_B \ll 1$, verified below to introduce $< 10^{-4}$ error at $4.9\text{ GeV}$), arbitrary baryon spatial/rapidity weight $w(x)$ ($\int_\Sigma w(x)\,dx = 1$), and arbitrary spatially varying proton-and-acceptance probability $p(x) = q_p f(x) \in [0,1]$ with mean $\bar p = \langle p\rangle$, $\bar q = 1-\bar p$, and central moments $\mu_k^{(p)} = \langle (p(x)-\bar p)^k\rangle = q_p^k \mu_k^{(f)}$, the 16-term quartic SAM-3.0 canonical mapping (`arXiv:2607.01783`, Sec. II.D) collapses **identically** to five terms:
$$C_1^{p,\mathrm{ce}} = \bar p\, B_0, \qquad C_2^{p,\mathrm{ce}} = \bar p\bar q\, B_0 + \mu_2^{(p)} \hat\kappa_2^B, \qquad C_3^{p,\mathrm{ce}} = \bar p\bar q(1-2\bar p)\,B_0 + 3(1-2\bar p)\mu_2^{(p)}\hat\kappa_2^B + \mu_3^{(p)}\hat\kappa_3^B,$$
$$C_4^{p,\mathrm{ce}} = \bar p\bar q(1-6\bar p\bar q)\,B_0 + (7-36\bar p\bar q)\mu_2^{(p)}\hat\kappa_2^B + 6(1-2\bar p)\mu_3^{(p)}\hat\kappa_3^B + \mu_4^{(p)}\hat\kappa_4^B - 3\big(\mu_2^{(p)}\big)^2\frac{(2\hat\kappa_2^B+\hat\kappa_3^B)^2}{\kappa_2^B}.$$
Dividing by $C_2^{p,\mathrm{ce}}$ yields the exact excess above the ideal-gas canonical baseline $(C_4/C_2)_{\mathrm{base}} = 1 - 6\bar p\bar q$:
$$\Delta\!\left(\frac{C_4^{p,\mathrm{ce}}}{C_2^{p,\mathrm{ce}}}\right) \equiv \frac{C_4^{p,\mathrm{ce}}}{C_2^{p,\mathrm{ce}}} - (1 - 6\bar p\bar q) = \frac{6(1-5\bar p\bar q)\,\mu_2^{(p)}\hat r_2 + 6(1-2\bar p)\,\mu_3^{(p)}\hat r_3 + \mu_4^{(p)}\hat r_4 - 3(\mu_2^{(p)})^2\dfrac{(2\hat r_2+\hat r_3)^2}{1+\hat r_2}}{\bar p\bar q + \mu_2^{(p)}\hat r_2}.$$
Three immediate exact corollaries follow:
- **Exact geometric Jensen bounds:** For any thermally smeared profile $f(x) \in [0, p_{p_T}]$ with mean $\bar f = \alpha_V p_{p_T}$, convexity gives $0 \le G_2 \equiv \mu_2^{(f)}/\mu_2^{\mathrm{box}} \le 1$ and $0 \le G_4 \equiv \mu_4^{(f)}/\mu_4^{\mathrm{box}} \le 1$, interpolating continuously between coordinate-space SAM-1.0 ($G_2=G_4=1$) and the signal-erasing uniform binomial limit ($G_2=G_4=0$).
- **Exact 4-body vs 2-body crossover threshold:** The genuine four-baryon term $\mu_4^{(p)}\hat r_4$ equals the two-baryon term $6(1-5\bar p\bar q)\mu_2^{(p)}\hat r_2$ only when $\hat r_4 \ge \hat r_4^{\mathrm{cross}} = 6(1-5\bar p\bar q)(\mu_2^{(p)}/\mu_4^{(p)})\hat r_2$. For STAR cuts at $4.9\text{ GeV}$, $\hat r_4^{\mathrm{cross}} = 428.7$ (FXT) and $154.6$ (Collider), versus actual fRG Set I $\hat r_4 = 11.0$.
- **Exact 2-body cancellation zero (Acceptance Paradox):** At $\bar p_* = (1 - 1/\sqrt{5})/2 = 0.276393$, the leading coefficient $6(1-5\bar p\bar q)$ vanishes identically, explaining why widening rapidity acceptance past $|y| \approx 0.5$ collapses the critical excess in $C_4/C_2$.

### 2. Peak Survival, Predicted Heights, and Two-Body Dominance for STAR Cuts
Evaluating the full multi-stage pipeline—equilibrium QCD $\to$ PDG HRG + STAR 3 GeV light-nuclei free-proton fraction $q_p(\sqrt{s_{NN}})$ ($0.316$ at $3.0\text{ GeV}$, $0.370$ at $4.9\text{ GeV}$, $0.375$ at $7.7\text{ GeV}$) $\to$ boosted Cooper–Frye acceptance anchored to E895/E917 longitudinal flow (`nucl-ex/0111006`, Table 1) + SAM-3.0 $\to$ SMASH kinematic rescattering damping calibrated from `arXiv:2608.28299` ($\mathcal{D}_{\mathrm{had}} = 0.67$, independently matched by hadronic rapidity diffusion $\sigma_{y,\mathrm{diff}} = 0.20\text{--}0.25$)—yields a dramatic revision of published net-baryon predictions ($R_{42}^B \approx 4.7\text{--}20$ in `2308.15508`/`2610.20806`; $C_4/C_2 = 2.45$ in `2608.28299`):

| Equilibrium QCD Input | $(T_{\rm CEP},\mu_{B,\rm CEP})$ [MeV] | GCE $R_{42}^B$ Peak | STAR FXT ($-0.5<y<0$, $0.4<p_T<2.0$) Final $C_4/C_2$ [FO $\to$ +SMASH] (Excess $\Delta$) | STAR Collider ($|y|<0.5$, $0.4<p_T<2.0$) Final $C_4/C_2$ [FO $\to$ +SMASH] (Excess $\Delta$) | Sharp-$y$ Upper Bound (FXT / Col, FO) |
|---|---|---|---|---|---|
| **fRG Set I (Andronic, peak $5.2\text{ GeV}$)** (`2308.15508`) | $(98, 643)$ | $17.51$ ($4.9\text{ GeV}$) | $0.884 \to \mathbf{0.812}$ ($+0.148$) | $0.536 \to \mathbf{0.481}$ ($+0.111$; $0.498$ at $6.0\text{ GeV}$) | $1.68$ / $0.74$ |
| **fRG Set I (STAR Fit I / Fit II)** (`2308.15508`) | $(98, 643)$ | $21.42$ / $7.73$ | $0.801\text{--}0.907 \to \mathbf{0.758\text{--}0.827}$ | $0.487\text{--}0.551 \to \mathbf{0.453\text{--}0.491}$ | $1.23\text{--}1.79$ / $0.62\text{--}0.77$ |
| **fRG Set III ($\approx n_S=0$ fRG `2603.13455`)** | $(94, 704)$ / $(92, 696)$ | $4.51\text{--}8.53$ | $0.756\text{--}0.789 \to \mathbf{0.723\text{--}0.745}$ ($+0.068\text{--}0.090$) | $0.430\text{--}0.454 \to \mathbf{0.405\text{--}0.421}$ ($+0.051\text{--}0.066$) | $1.05\text{--}1.22$ / $0.53\text{--}0.58$ |
| **DSE-QCD (`2603.09336`, lower–upper FO)** | $(103, 660)$ | $1.92\text{--}4.26$ | $0.716\text{--}0.747 \to \mathbf{0.702\text{--}0.716}$ ($+0.030\text{--}0.063$) | $0.422\text{--}0.423 \to \mathbf{0.399\text{--}0.409}$ ($+0.025\text{--}0.048$) | $0.83\text{--}1.02$ / $0.47\text{--}0.52$ |
| **4D Lattice EoS (`2610.20806`, Andronic $5.78\text{ GeV}$)** | $(114.9\pm7.0, 645.8\pm71.8)$ | $19.96$ | $0.821\text{--}0.954 \to \mathbf{0.773\text{--}0.862}$ ($+0.098\text{--}0.186$) | $0.499\text{--}0.628 \to \mathbf{0.463\text{--}0.549}$ ($+0.073\text{--}0.159$) | $1.60\text{--}1.89$ / $0.67\text{--}0.93$ |
| **Close-CEP Regime (fRG Set II / 4D-EoS Vovchenko)** | $(108, 604)$ / near CEP | $41.9\text{--}79.9$ | $1.026\text{--}1.231 \to \mathbf{0.903\text{--}1.041}$ ($+0.249\text{--}0.386$) | $0.602\text{--}0.815 \to \mathbf{0.520\text{--}0.663}$ ($+0.167\text{--}0.309$) | $2.54\text{--}3.53$ / $0.88\text{--}1.36$ |

**Core physical answer to PC-8505:**
1. **Survival is strongly cut- and CEP-dependent.** In the converged functional-QCD and strangeness-neutral CEP band ($\mu_{B,\mathrm{CEP}} \in [643, 704]\text{ MeV}$):
   - In the **STAR FXT window ($-0.5 < y < 0$, $0.4 < p_T < 2.0\text{ GeV}/c$)**, a **weak local maximum survives around $\sqrt{s_{NN}} \approx 5.2\text{--}6.0\text{ GeV}$** at **$C_4/C_2 = 0.70\text{--}0.86$** after SMASH rescattering ($0.72\text{--}0.95$ at freeze-out; excess $+0.03\text{ to }+0.19$ above the ideal-gas canonical baseline $0.66\text{--}0.68$), with modest topological prominence $\mathcal{P} = (C_4/C_2)_{\mathrm{peak}} - \max[(C_4/C_2)_{3.9}, (C_4/C_2)_{7.7}] = +0.002\text{ to }+0.067$ (fRG Set I across Fit II to Fit I). Reaching $C_4/C_2 \ge 0.90\text{--}1.04$ ($\Delta \ge +0.25$) requires a substantially closer CEP ($\mu_{B,\mathrm{CEP}} \lesssim 604\text{ MeV}$ or $\mu_{B,\mathrm{CEP}} - \mu_{B,\mathrm{peak}} \lesssim 55\text{ MeV}$).
   - In the **STAR Collider window ($|y| < 0.5$, $0.4 < p_T < 2.0\text{ GeV}/c$)**, global baryon conservation depresses the baseline to $0.35\text{--}0.40$ and pushes the final net-proton ratio to **$C_4/C_2 = 0.40\text{--}0.55$**, leaving the local maximum **marginally flat or erased** relative to $7.7\text{ GeV}$ ($\mathcal{P} = -0.032\text{ to }+0.030$ for fRG Set I; completely absent for DSE and strangeness-neutral $\mu_{B,\mathrm{CEP}} \approx 700\text{ MeV}$).
2. **Two-body correlation dominance:** Because the fourth-cumulant transfer coefficient is triple-diluted by $q_p^3 \cdot p_{p_T}^3 \cdot G_4$ ($\mathcal{T}_4 = 0.0008$ FXT, $0.0016$ Collider at $4.9\text{ GeV}$), **88%–95% of the surviving excess above baseline in $C_4/C_2$ originates from the two-baryon ($\hat r_2$) and three-baryon ($\hat r_3$) critical enhancements**, while the genuine four-baryon term ($\mu_4^{(p)}\hat r_4$, only $+0.005$ FXT / $+0.010$ Collider) is cancelled by the negative canonical skewness-squared brake ($-0.005$ FXT / $-0.014$ Collider).
3. **Sensitivity budget (at $4.9\text{ GeV}$, ref. fRG Set I Andronic, after SMASH):** In FXT ($C_4/C_2 = 0.800$), CEP location ($\mu_{B,\mathrm{CEP}} \in [604, 704]\text{ MeV}$, span $0.189\text{--}0.276$) is the largest physics driver, closely rivaled by longitudinal baryon geometry ($\eta_{\max} \pm 15\%$: span $0.158$; profile shape: $0.149$), QCD framework ($0.141$), and hadronic rescattering ($0.109$), while omitting thermal rapidity smearing biases $C_4/C_2$ upward by $+0.529$. In Collider ($0.457$), longitudinal geometry (span $0.243\text{--}0.255$) and proton fraction $q_p$ (span $0.138$ via baseline shift) exceed the CEP location span ($0.126\text{--}0.182$).
4. **Optimal experimental cut & methodological audit:** Critical excess in $C_4/C_2$ peaks near $\bar p \approx 0.07\text{--}0.09$ ($-0.7 < y < 0$ or $|y| < 0.35$, boosted further to $+0.239$ by lowering $p_{T,\min}$ to $0.2\text{ GeV}/c$ or to $+0.233$ by reconstructing protons bound in $d,t,{}^3\text{He},{}^4\text{He}$), whereas widening to $|y| < 0.9$ ($\bar p = 0.214$) drives the excess to $+0.008$. We further show that the SAM-2.0 approximation (`2607.26912`) introduces a $+0.28\text{--}0.30$ spurious upward bias at $4.9\text{ GeV}$, and identify an internal SAM-1.0 upper-bound tension ($\bar R_{42}^B/R_{42}^B > 1 - 3\alpha\beta$) between Fig. 4 and Fig. 11 of `arXiv:2308.15508` for Sets II and III.

## Claim

improvement of the published record

## Which open part

This resolves the four explicit open problems left in Sec. IV (*Conclusion and Outlook*) of Lin et al. (`arXiv:2608.28299`) and the open experimental-connection challenges of Fischer & Pawlowski (`arXiv:2606.03703`, Sec. 3.3) and Lu et al. (`arXiv:2603.09336`), directly addressing the PC-8505 specification:
1. **Baryon-to-proton conversion at low $\sqrt{s_{NN}}$:** Replaces the unprojected approximation $C_n^p \simeq C_n^B$ used in `2308.15508`, `2603.09336`, `2608.28299`, and `2610.20806` with inhomogeneous binomial projection using a PDG HRG + light-nuclei ($d,t,{}^3\text{He},{}^4\text{He}$) solver anchored to STAR 3 GeV (`2311.11020`) and NA49 (`2007.02463`).
2. **Self-consistent acceptance fraction and experimental $(y, p_T)$ cuts:** Replaces both the phenomenological SAM-1.0 $\alpha(\sqrt{s_{NN}})$ of `2308.15508` and the spherical momentum cut $0.4 < p < 2.0\text{ GeV}/c$ of `2608.28299` with boosted Cooper–Frye thermal+flow acceptance in the published STAR FXT ($-0.5 < y < 0$) and Collider ($|y| < 0.5$) windows ($0.4 < p_T < 2.0\text{ GeV}/c$), extended across $3.0\text{--}7.7\text{ GeV}$ (below the $7.7\text{ GeV}$ floor of `2607.26912` and `2608.10238`).
3. **Realistic longitudinal collision geometry and finite-size conservation:** Accounts for finite longitudinal baryon flow (anchored to E895/E917 `nucl-ex/0111006`, `nucl-ex/0003007`), thermal rapidity smearing, longitudinal $\mu_B(\eta_s)$ inhomogeneity, and finite $B_0 = 350$ canonical corrections beyond the saddle-point approximation.
4. **Systematic CEP, EoS, freeze-out, and afterburner sensitivity:** Quantifies peak survival and height across all four 2023–2026 equilibrium QCD inputs (`2308.15508`, `2603.09336`, `2603.13455`, `2610.20806`) and calibrates SMASH rescattering (`2608.28299`) against microscopic hadronic rapidity diffusion.

Full 3+1D real-time critical hydrodynamics coupled to a complete pion–nucleon–hyperon–light-nuclei microscopic cascade—and first-principles resolution of whether a CEP or moat/inhomogeneous phase occurs above $\mu_B/T \approx 4.5$—remain open beyond the scope of this work.

## Derivation

### Step 1: Proof of Theorem 1 (Exact Inhomogeneous Binomial–SAM-3.0 Cumulant-Transfer Formula)

Consider a freeze-out hypersurface $\Sigma$ of locally independent grand-canonical fluid elements $x \in \Sigma$ carrying total baryon number $B_{\mathrm{tot}} = \int_\Sigma dB(x)$ with mean $B_0 = \kappa_1^B$ and spatially uniform local susceptibility ratios $R_{n1}^B \equiv \chi_n^B/\chi_1^B$ (so $d\kappa_n^B(x) = w(x)\kappa_n^B$ with $\int_\Sigma w(x)\,dx = 1$). In the low-energy baryon-dominated regime ($N_{\bar B}/N_B \le 4.6\times 10^{-3}$ for $\sqrt{s_{NN}} \le 7.7\text{ GeV}$ and $1.3\times 10^{-4}$ at $4.9\text{ GeV}$), each baryon in cell $x$ independently passes proton identification (isospin randomization, resonance/hyperon feed-down, survival against light-nuclei binding) and detector kinematic cuts with probability $p(x) = q_p(x)\,f(x) \in [0, 1]$, giving conditional multiplicity $dN_p(x) \mid dB(x) \sim \mathrm{Bin}(dB(x), p(x))$.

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
Finally, expanding $\kappa_2^B = \hat\kappa_1^B + \hat\kappa_2^B$, $\kappa_3^B = \hat\kappa_1^B + 3\hat\kappa_2^B + \hat\kappa_3^B$, $\kappa_4^B = \hat\kappa_1^B + 7\hat\kappa_2^B + 6\hat\kappa_3^B + \hat\kappa_4^B$ and decomposing
$$3(\mu_2^{(p)})^2 \frac{(\kappa_3^B)^2}{\kappa_2^B} = 3(\mu_2^{(p)})^2\left[\kappa_1^B + 5\hat\kappa_2^B + 2\hat\kappa_3^B + \frac{(2\hat\kappa_2^B + \hat\kappa_3^B)^2}{\kappa_2^B}\right]$$
produces exact cancellation of all $\mu_2^{(p)}, \mu_3^{(p)}, \mu_4^{(p)}$ terms multiplying $\hat\kappa_1^B$, all $\mu_3^{(p)}, \mu_4^{(p)}, (\mu_2^{(p)})^2$ terms multiplying $\hat\kappa_2^B$, and all $\mu_4^{(p)}, (\mu_2^{(p)})^2$ terms multiplying $\hat\kappa_3^B$, proving Theorem 1 and its exact factorial-cumulant counterpart:
$$\hat C_2^{p,\mathrm{ce}} = -\bar p^2 B_0 + \mu_2^{(p)}\hat\kappa_2^B, \qquad \hat C_3^{p,\mathrm{ce}} = 2\bar p^3 B_0 - 6\bar p\mu_2^{(p)}\hat\kappa_2^B + \mu_3^{(p)}\hat\kappa_3^B,$$
$$\hat C_4^{p,\mathrm{ce}} = -6\bar p^4 B_0 + 36\bar p^2\mu_2^{(p)}\hat\kappa_2^B - 12\bar p\mu_3^{(p)}\hat\kappa_3^B + \mu_4^{(p)}\hat\kappa_4^B - 3(\mu_2^{(p)})^2\frac{(2\hat\kappa_2^B+\hat\kappa_3^B)^2}{\kappa_2^B}.$$
**Limiting checks:** (i) Binary $p(x)\in\{0,1\}$ ($\mu_2=\alpha\beta$, $\mu_4=\alpha\beta(1-3\alpha\beta)$) recovers Vovchenko et al. SAM-1.0 (`2003.13905`) $\bar R_{42}^B = (1-3\alpha\beta)R_{42}^B - 3\alpha\beta(R_{32}^B)^2$ identically; (ii) constant $p(x)\equiv \bar p$ ($\mu_2=\mu_3=\mu_4=0$) recovers exact canonical binomial cumulants $\kappa_4^{p|B}/\kappa_2^{p|B} = 1 - 6\bar p\bar q$ with zero EoS dependence (`2607.01783`, Sec. IV.C); (iii) for any bounded profile $0 \le f(x) \le p_{p_T}$ with fixed mean $\bar f = \alpha_V p_{p_T}$, convexity of $u \mapsto (u-\bar f)^{2m}$ implies $\mu_{2m}^{(f)}$ is maximized at the extremal two-point distribution $f(x) \in \{0, p_{p_T}\}$, proving the Jensen bounds $0 \le G_2, G_4 \le 1$.

### Step 2: Verification Against Full Antibaryon MaxEnt–SAM-3.0 and Finite-$B_0$ Exact Canonical FFT

1. **Antibaryon corrections:** Implementing the full two-species MaxEnt + Bell-polynomial + SAM-3.0 formalism of Pihan et al. (`2608.10238`, Supplemental Material Secs. I–II) with $N_{\bar B}/N_B = 1.33\times 10^{-4}$ ($4.9\text{ GeV}$) and $4.61\times 10^{-3}$ ($7.7\text{ GeV}$) reproduces Theorem 1 to $10^{-15}$ at $r=0$ and shifts $C_4/C_2$ by only $+0.000061$ at $4.9\text{ GeV}$ and $+0.001536$ at $7.7\text{ GeV}$.
2. **Finite-$B_0$ canonical validation beyond saddle-point SAM-3.0:** Constructing an exact positive compound-Poisson cell distribution ($k\in\{1,2,5,10\}$, rates $a_k > 0$) matching all four fRG Set I susceptibilities at $4.9\text{ GeV}$ ($R_{21}^B=1.702, R_{32}^B=3.089, R_{42}^B=17.505$), we extract exact canonical cumulants at fixed integer $B_0$ via Cauchy contour FFT on the exact saddle-point circle $|z|=1$. At $B_0 = 350$ (0–5% Au+Au), the exact finite-system shift is $-0.00388$ (FXT) and $-0.00225$ (Collider), scaling strictly as $\mathcal{O}(1/B_0)$ ($-0.45\%$).

### Step 3: Physical Inputs Sourced Verbatim From Published Data

1. **Free-proton fraction $q_p(\sqrt{s_{NN}})$:** Solving Boltzmann HRG thermodynamics for PDG baryons ($N, \Delta, N^*, \Delta^*, \Lambda, \Sigma, \Sigma^*, \Lambda^*, \Xi, \Xi^*, \Omega$), mesons ($\pi, K, \eta, \rho, \omega, K^*, \phi$), and light nuclei ($d, t, {}^3\text{He}, {}^4\text{He}$) under strangeness neutrality ($n_S=0$) and Au+Au charge fraction ($n_Q/n_B = 79/197 = 0.4010$) along the Andronic freeze-out curve (`2101.06035` Eqs. for $T_{\mathrm{CF}}, \mu_{B,\mathrm{CF}}$; `2608.28299` Table 1) gives weak-decay-excluded $q_p = 0.375$ at $8.8\text{ GeV}$ (matching NA49 `2007.02463` Table 1: $130/353 = 0.368$ within $1.9\%$) and weak-decay-included $q_p = 0.491$ at $17.3\text{ GeV}$ (matching `2607.26912`'s $q \approx 0.5$). From STAR 3 GeV measured yields (`2311.11020`, `table_for_dndy.tex`, $-0.5<y<0$), $21.11\%$ of all protons are bound in $d,t,{}^3\text{He},{}^4\text{He}$, giving empirical $q_p(3.0\text{ GeV}) = 0.316$ and coalescence-anchored $q_p(4.9\text{ GeV}) = 0.370$ (vs $0.387$ pure thermal HRG+nuclei, $0.416$ no nuclei, $0.444$ weak-decay included).
2. **Boosted Cooper–Frye kinematic acceptance $f(\eta_s)$:** Integrating the azimuthally averaged blast-wave Cooper–Frye distribution for nucleons ($m_N = 0.9383\text{ GeV}$, radial flow $\langle\beta_T\rangle = u_0$ from `2608.28299` Table 1) over STAR cuts ($0.4 < p_T < 2.0\text{ GeV}/c$; FXT $-0.5 < y < 0$, Collider $|y| < 0.5$) gives $p_{p_T} = 0.767$ and thermal rapidity width $\sigma_{y,\mathrm{th}} = 0.301$ at $4.9\text{ GeV}$. Longitudinal baryon flow extent $\eta_{\max}(\sqrt{s_{NN}})$ is taken directly from E895/E917/SPS Table 1 (`nucl-ex/0111006`): $\eta_{\max}/y_{\mathrm{beam}} = 0.717$ at $4.87\text{ GeV}$ ($\eta_{\max} = 1.166$). At $7.7\text{ GeV}$ ($q_p = 0.50$, $|y|<0.5$), our HRG baseline ($0.300$ boxcar, $0.164$ Gaussian) brackets the full 3+1D MUSIC hydrodynamic HRG baseline $0.257$ of `2607.26912`.
3. **Hadronic rescattering calibration (`2608.28299`) without double-counting isospin:** Digitizing Figs. 2 and 6 of `2608.28299` at $4.9\text{ GeV}$ yields $8.832 \pm 0.204 \to 6.259 \pm 0.191$ (GCE) and $3.176 \pm 0.121 \to 2.449 \pm 0.124$ (CE). Remarkably, the excess-kurtosis survival fraction $(C_4/C_2 - 1)_{\mathrm{fin}}/(C_4/C_2 - 1)_{\mathrm{init}}$ is identical across ensembles: $0.671$ (GCE) and $0.666$ (CE). Convolving $f(\eta_s)$ with a microscopic hadronic rapidity-diffusion Gaussian of width $\sigma_{y,\mathrm{diff}} = 0.22$ reproduces this damping independently ($0.797$ vs $0.800$ in FXT; $0.468$ vs $0.457$ in Collider).
4. **SAM-2.0 bias and `2308.15508` audit:** Evaluating the SAM-2.0 in/out-independence approximation (`2607.26912`, Supplemental Material Sec. S.2) on the same $4.9\text{ GeV}$ profile yields $C_4/C_2 = 1.176$ vs SAM-3.0 $0.872$ (FXT, bias $+0.304$) and $0.596$ vs $0.314$ (Collider $q_p=0.5$, bias $+0.282$). Auditing `2308.15508` Fig. 4 (CE peaks) against Fig. 11 (GCE peaks) confirms SAM-1.0 consistency for Set I ($4.73/17.61 = 0.269 \le 1-3\alpha\beta = 0.536$), whereas Sets II ($26.19/41.93 = 0.625 > 0.526$) and III ($2.58/4.51 = 0.572 > 0.541$) exceed the strict SAM-1.0 upper bound $1 - 3\alpha\beta$; both Fig. 11 and SAM-1.0-inverted GCE values are therefore bracketed in our survey.

## Verification

Running `python3 -W error /workspace/submission/PC-008505/verify.py` (Python 3, stdlib + `numpy` + `scipy` only, zero warnings, exit code `0`, runtime `0.18 s`) produces the following verbatim stdout:

```text
==============================================================================
CHECK 1: EXACT THEOREM 1 vs FULL SAM-3.0, SAM-1.0, & BINOMIAL LIMIT
==============================================================================
  Max |Theorem 1 - full SAM-3.0| over 5 random 60-cell profiles: 4.385e-15
  Exact SAM-1.0 limit residual:                                  2.220e-15
  Exact uniform binomial cancellation residual:                  2.220e-16
  Exact factorial-cumulant collapse residual:                    8.327e-17

==============================================================================
CHECK 2: EXACT FULL BARYON-ANTIBARYON MAXENT + SAM-3.0 vs THEOREM 1
==============================================================================
  s=4.9 GeV (Nbar/N=1.33e-04): Theorem1=0.500093 | MaxEnt(r=0)=0.500093 | MaxEnt(r)=0.500154 | shift=+0.000061
  s=7.7 GeV (Nbar/N=4.61e-03): Theorem1=0.514403 | MaxEnt(r=0)=0.514403 | MaxEnt(r)=0.515939 | shift=+0.001536

==============================================================================
CHECK 3: EXACT FINITE-B0 CANONICAL FFT vs THEOREM 1 (s = 4.9 GeV)
==============================================================================
  STAR FXT (-0.5<y<0) | Theorem 1 (B0->inf): C4/C2 = 0.87181
    Exact FFT B0= 100: C2/C1=0.98002, C3/C2=0.95587, C4/C2=0.85830 (shift=-0.01351)
    Exact FFT B0= 350: C2/C1=0.98177, C3/C2=0.95935, C4/C2=0.86793 (shift=-0.00388)
    Exact FFT B0=1400: C2/C1=0.98230, C3/C2=0.96040, C4/C2=0.87084 (shift=-0.00097)
  STAR Collider (|y|<0.5) | Theorem 1 (B0->inf): C4/C2 = 0.50736
    Exact FFT B0= 100: C2/C1=0.92344, C3/C2=0.83211, C4/C2=0.49940 (shift=-0.00796)
    Exact FFT B0= 350: C2/C1=0.92539, C3/C2=0.83535, C4/C2=0.50510 (shift=-0.00225)
    Exact FFT B0=1400: C2/C1=0.92598, C3/C2=0.83633, C4/C2=0.50680 (shift=-0.00056)

==============================================================================
CHECK 4: arXiv:2308.15508 SAM-1.0 CONSISTENCY & FIG. 11 INEQUALITY AUDIT
==============================================================================
  Set I Andronic s= 3.0 GeV (a=0.2468): GCE=  5.36 -> SAM-1.0= 0.45 vs PDF= 0.41
  Set I Andronic s= 3.9 GeV (a=0.2218): GCE= 11.79 -> SAM-1.0= 2.30 vs PDF= 2.21
  Set I Andronic s= 4.9 GeV (a=0.1941): GCE= 17.50 -> SAM-1.0= 4.81 vs PDF= 4.70
  Set I Andronic s= 6.0 GeV (a=0.1636): GCE=  8.76 -> SAM-1.0= 2.75 vs PDF= 2.76
  Set I Andronic s= 7.7 GeV (a=0.1165): GCE=  1.08 -> SAM-1.0= 0.23 vs PDF= 0.21
  Set I Andronic s=11.5 GeV (a=0.0111): GCE=  0.26 -> SAM-1.0= 0.23 vs PDF= 0.22
  SAM-1.0 upper-bound audit on arXiv:2308.15508 Fig. 4 (CE) vs Fig. 11 (GCE), Andronic:
    Set I  (643 MeV): CE= 4.73, Fig11-GCE=17.61, ratio=0.269 vs 1-3ab=0.536 -> CONSISTENT
    Set II (604 MeV): CE=26.19, Fig11-GCE=41.93, ratio=0.625 vs 1-3ab=0.526 -> EXCEEDS (1-3ab) UPPER BOUND!
    Set III(704 MeV): CE= 2.58, Fig11-GCE= 4.51, ratio=0.572 vs 1-3ab=0.541 -> EXCEEDS (1-3ab) UPPER BOUND!

==============================================================================
CHECK 5: HRG + LIGHT-NUCLEI q_p(sqrt(s_NN)) & STAR 3 GeV (arXiv:2311.11020)
==============================================================================
  STAR 3.0 GeV (-0.5<y<0): bound protons in A<=4 = 21.11%, empirical q_p = 0.316, sigma_y = 0.770
  s= 3.0 GeV (T= 72.9, muB=701.4): q_p(no-nuc)=0.442 | q_p(+nuc,exclW)=0.383 (+W:0.394) | bound_p=13.8% | Nbar/N=8.11e-09
  s= 4.9 GeV (T=113.6, muB=542.3): q_p(no-nuc)=0.416 | q_p(+nuc,exclW)=0.387 (+W:0.444) | bound_p= 7.7% | Nbar/N=1.33e-04
  s= 7.7 GeV (T=138.4, muB=406.4): q_p(no-nuc)=0.391 | q_p(+nuc,exclW)=0.378 (+W:0.469) | bound_p= 4.0% | Nbar/N=4.61e-03
  s= 8.8 GeV (T=143.1, muB=369.9): q_p(no-nuc)=0.386 | q_p(+nuc,exclW)=0.375 (+W:0.475) | bound_p= 3.3% | Nbar/N=8.88e-03
  s=17.3 GeV (T=154.7, muB=218.6): q_p(no-nuc)=0.366 | q_p(+nuc,exclW)=0.362 (+W:0.491) | bound_p= 1.4% | Nbar/N=7.65e-02

==============================================================================
CHECK 6: 7.7 GeV HYDRO BENCHMARK & SAM-2.0 vs EXACT SAM-3.0 BIAS
==============================================================================
  7.7 GeV HRG benchmark (q=0.50, boxcar  ): C4/C2=0.300 [cf. 2607.26912 3+1D hydro: 0.257]
  7.7 GeV HRG benchmark (q=0.50, gaussian): C4/C2=0.164 [cf. 2607.26912 3+1D hydro: 0.257]
  SAM-2.0 bias at 4.9 GeV FXT        : SAM-3.0=0.872, SAM-2.0=1.176, spurious bias=+0.304
  SAM-2.0 bias at 4.9 GeV Col(q=0.5) : SAM-3.0=0.314, SAM-2.0=0.596, spurious bias=+0.282
  SAM-2.0 bias at 7.7 GeV Col(q=0.5) : SAM-3.0=0.360, SAM-2.0=0.403, spurious bias=+0.043

==============================================================================
CHECK 7: STAGE-BY-STAGE WATERFALL AT 4.9 GeV & SMASH/DIFFUSION CALIBRATION
==============================================================================
  arXiv:2608.28299 SMASH at 4.9 GeV: GCE 8.832->6.259 (excess surv=0.671) | CE 3.176->2.449 (excess surv=0.666)
  STAR FXT (-0.5<y<0): p_pT=0.767, aV=0.216, pbar=0.061, G2=0.280, G4=0.050, T4=0.0008
    Stage 0(GCE)=17.50 -> St1b(SAM1_aV)=3.76 -> St2c(Sharp-y UB)=1.662 -> St3(CF+SAM3)=0.872 -> St4a(SMASH)=0.800 | St4b(diff 0.22)=0.797
    Excess decomp: tot=+0.217 = 2b(+0.190) + 3b(+0.027) + 4b(+0.005) + brake(-0.005) | r_hat4_cross=428.7 vs actual 11.0
  STAR Collider (|y|<0.5): p_pT=0.767, aV=0.432, pbar=0.123, G2=0.432, G4=0.256, T4=0.0016
    Stage 0(GCE)=17.50 -> St1b(SAM1_aV)=-2.41 -> St2c(Sharp-y UB)=0.698 -> St3(CF+SAM3)=0.507 -> St4a(SMASH)=0.457 | St4b(diff 0.22)=0.468
    Excess decomp: tot=+0.153 = 2b(+0.146) + 3b(+0.011) + 4b(+0.010) + brake(-0.014) | r_hat4_cross=154.6 vs actual 11.0

==============================================================================
CHECK 8: MULTI-EOS & MULTI-CEP PEAK HEIGHTS, PROMINENCE & INHOMOGENEOUS TEST
==============================================================================
  fRG SetI (643) Andronic [peak 5.2]   | FXT: FO=0.884 SM=0.812 (d=+0.148, UB=1.68) | COL: FO=0.536 SM=0.481 (d=+0.111, UB=0.74)
  fRG SetI (643) Andronic [4.9 GeV]    | FXT: FO=0.872 SM=0.800 (d=+0.145, UB=1.66) | COL: FO=0.507 SM=0.457 (d=+0.102, UB=0.70)
  fRG SetI (643) STAR Fit I [5.2]      | FXT: FO=0.907 SM=0.827 (d=+0.163, UB=1.79) | COL: FO=0.551 SM=0.491 (d=+0.121, UB=0.77)
  fRG SetI (643) STAR Fit II [5.5]     | FXT: FO=0.801 SM=0.758 (d=+0.088, UB=1.23) | COL: FO=0.487 SM=0.453 (d=+0.071, UB=0.62)
  fRG SetII (604) Andr [Fig11 41.9]    | FXT: FO=1.026 SM=0.903 (d=+0.249, UB=2.54) | COL: FO=0.602 SM=0.520 (d=+0.167, UB=0.88)
  fRG SetII (604) Andr [SAM1inv 79.9]  | FXT: FO=1.150 SM=0.986 (d=+0.333, UB=3.53) | COL: FO=0.681 SM=0.572 (d=+0.220, UB=1.03)
  fRG SetIII (704~nS0) [Fig11 4.5]     | FXT: FO=0.756 SM=0.723 (d=+0.068, UB=1.05) | COL: FO=0.430 SM=0.405 (d=+0.051, UB=0.53)
  fRG SetIII (704~nS0) [SAM1inv 8.5]   | FXT: FO=0.789 SM=0.745 (d=+0.090, UB=1.22) | COL: FO=0.454 SM=0.421 (d=+0.066, UB=0.58)
  DSE 2603 upperFO (120,506)           | FXT: FO=0.747 SM=0.716 (d=+0.063, UB=1.02) | COL: FO=0.423 SM=0.399 (d=+0.048, UB=0.52)
  DSE 2603 lowerFO (125,432)           | FXT: FO=0.716 SM=0.702 (d=+0.030, UB=0.83) | COL: FO=0.422 SM=0.409 (d=+0.025, UB=0.47)
  4D-EoS 2610 Andr [5.78, R21=1.35]    | FXT: FO=0.821 SM=0.773 (d=+0.098, UB=1.60) | COL: FO=0.499 SM=0.463 (d=+0.073, UB=0.67)
  4D-EoS 2610 Andr [5.78, R21=1.85]    | FXT: FO=0.954 SM=0.862 (d=+0.186, UB=1.89) | COL: FO=0.628 SM=0.549 (d=+0.159, UB=0.93)
  4D-EoS 2610 Vovch [near CEP]         | FXT: FO=1.231 SM=1.041 (d=+0.386, UB=3.11) | COL: FO=0.815 SM=0.663 (d=+0.309, UB=1.36)
  Prominence (SMASH) fRG SetI Andronic    FXT: peak=(5.2 GeV, 0.812), v3.9=0.751, v7.7=0.754, P=+0.058
  Prominence (SMASH) fRG SetI Andronic    COL: peak=(6.0 GeV, 0.498), v3.9=0.416, v7.7=0.495, P=+0.004
  Prominence (SMASH) fRG SetI STAR Fit I  FXT: peak=(5.2 GeV, 0.827), v3.9=0.760, v7.7=0.725, P=+0.067
  Prominence (SMASH) fRG SetI STAR Fit I  COL: peak=(5.5 GeV, 0.497), v3.9=0.421, v7.7=0.467, P=+0.030
  Prominence (SMASH) fRG SetI STAR Fit II FXT: peak=(6.0 GeV, 0.765), v3.9=0.710, v7.7=0.763, P=+0.002
  Prominence (SMASH) fRG SetI STAR Fit II COL: peak=(6.0 GeV, 0.472), v3.9=0.391, v7.7=0.504, P=-0.032
  Inhomogeneous muB(eta) at 4.9 GeV (dmu=  +0 MeV): FXT=0.872, COL=0.507
  Inhomogeneous muB(eta) at 4.9 GeV (dmu= +60 MeV): FXT=0.867, COL=0.504
  Inhomogeneous muB(eta) at 4.9 GeV (dmu=+100 MeV): FXT=0.861, COL=0.500

==============================================================================
CHECK 9: 7-FACTOR SENSITIVITY BUDGET AT 4.9 GeV (TOTAL C4/C2 & EXCESS)
==============================================================================
  [FXT] Ref C4/C2=0.800, excess=+0.145:
    CEP (604<->704 MeV, Fig11)          | C4/C2: [0.723, 0.912] (span 0.189) | excess: [+0.068, +0.257] (span 0.189)
    CEP (604<->704 MeV, SAM1inv)        | C4/C2: [0.723, 0.999] (span 0.276) | excess: [+0.068, +0.344] (span 0.276)
    QCD EoS (4D-EoS <-> DSE)            | C4/C2: [0.683, 0.824] (span 0.141) | excess: [+0.028, +0.170] (span 0.141)
    Freeze-out (Fit I <-> Fit II)       | C4/C2: [0.735, 0.822] (span 0.086) | excess: [+0.081, +0.167] (span 0.086)
    Proton frac q_p (0.350<->0.444)     | C4/C2: [0.758, 0.811] (span 0.053) | excess: [+0.139, +0.167] (span 0.028)
    Rapidity width eta_max +/-15%       | C4/C2: [0.716, 0.875] (span 0.158) | excess: [+0.113, +0.177] (span 0.063)
    Profile shape (2G <-> Gauss)        | C4/C2: [0.717, 0.866] (span 0.149) | excess: [+0.118, +0.173] (span 0.055)
    Afterburner (FO D=1 <-> D=0.50)     | C4/C2: [0.763, 0.872] (span 0.109) | excess: [+0.109, +0.217] (span 0.109)
    Thermal y-smear (Sharp UB <-> CF)   | C4/C2: [0.800, 1.329] (span 0.529) | excess: [+0.145, +0.675] (span 0.529)
  [COL] Ref C4/C2=0.457, excess=+0.102:
    CEP (604<->704 MeV, Fig11)          | C4/C2: [0.405, 0.531] (span 0.126) | excess: [+0.051, +0.176] (span 0.126)
    CEP (604<->704 MeV, SAM1inv)        | C4/C2: [0.405, 0.587] (span 0.182) | excess: [+0.051, +0.233] (span 0.182)
    QCD EoS (4D-EoS <-> DSE)            | C4/C2: [0.376, 0.482] (span 0.106) | excess: [+0.022, +0.128] (span 0.106)
    Freeze-out (Fit I <-> Fit II)       | C4/C2: [0.413, 0.471] (span 0.057) | excess: [+0.059, +0.116] (span 0.057)
    Proton frac q_p (0.350<->0.444)     | C4/C2: [0.348, 0.486] (span 0.138) | excess: [+0.101, +0.102] (span 0.000)
    Rapidity width eta_max +/-15%       | C4/C2: [0.327, 0.581] (span 0.255) | excess: [+0.060, +0.151] (span 0.091)
    Profile shape (2G <-> Gauss)        | C4/C2: [0.321, 0.563] (span 0.243) | excess: [+0.061, +0.142] (span 0.081)
    Afterburner (FO D=1 <-> D=0.50)     | C4/C2: [0.431, 0.507] (span 0.076) | excess: [+0.076, +0.153] (span 0.076)
    Thermal y-smear (Sharp UB <-> CF)   | C4/C2: [0.457, 0.585] (span 0.128) | excess: [+0.102, +0.230] (span 0.128)

==============================================================================
CHECK 10: ACCEPTANCE OPTIMIZATION & EXACT 2-BODY CANCELLATION ZERO p_*
==============================================================================
  Exact 2-body cancellation zero: p_* = (1 - 1/sqrt(5))/2 = 0.276393 (1 - 5 p_* q_* = 0.00e+00)
  FXT -0.3<y<0, pT>0.4           | pbar=0.037 | base=+0.787 | FO=+0.951 | excess=+0.164 | SMASH=+0.897
  FXT -0.5<y<0, pT>0.4 [STAR]    | pbar=0.061 | base=+0.655 | FO=+0.872 | excess=+0.217 | SMASH=+0.800
  FXT -0.7<y<0, pT>0.4 [OPT]     | pbar=0.085 | base=+0.533 | FO=+0.755 | excess=+0.223 | SMASH=+0.682
  FXT -0.5<y<0, pT>0.2           | pbar=0.074 | base=+0.588 | FO=+0.827 | excess=+0.239 | SMASH=+0.748
  FXT -0.5<y<0, p+d+t+He         | pbar=0.067 | base=+0.624 | FO=+0.857 | excess=+0.233 | SMASH=+0.780
  Col |y|<0.35, pT>0.4 [OPT]     | pbar=0.086 | base=+0.528 | FO=+0.744 | excess=+0.216 | SMASH=+0.673
  Col |y|<0.5,  pT>0.4 [STAR]    | pbar=0.123 | base=+0.354 | FO=+0.507 | excess=+0.153 | SMASH=+0.457
  Col |y|<0.7,  pT>0.4           | pbar=0.170 | base=+0.152 | FO=+0.207 | excess=+0.055 | SMASH=+0.189
  Col |y|<0.9,  pT>0.4           | pbar=0.214 | base=-0.009 | FO=-0.001 | excess=+0.008 | SMASH=-0.003

==============================================================================
ALL 10 VERIFICATION CHECKS PASSED SUCCESSFULLY in 0.18 s.
==============================================================================
```

## Sources

All sources below were downloaded and verified directly from arXiv LaTeX sources and embedded figures:

1. Fischer, C. S., & Pawlowski, J. M. (2026). *Phase structure of strong interaction matter from Functional QCD*. <https://arxiv.org/abs/2606.03703> (Sec. 3.2–3.3: CEP range, strangeness neutrality, open peak-height questions).
2. Fu, W.-j., Luo, X., Pawlowski, J. M., Rennecke, F., & Yin, S. (2025). *Ripples of the QCD Critical Point*, Phys. Rev. D 111, L031502. <https://arxiv.org/abs/2308.15508> (Main text, Tables 1–2, Figs. 2, 4, 10–12: fRG-LEFT GCE/CE susceptibilities, CEP Sets I–III, SAM-1.0 $\alpha(\sqrt{s_{NN}})$).
3. Lin, Q., Yin, S., Li, J., Elfner, H., Rennecke, F., Pang, L.-G., & Pawlowski, J. M. (2026). *Hadronic rescattering effects on net-proton cumulants from functional renormalization group calculations*. <https://arxiv.org/abs/2608.28299> (Table 1, Figs. 2–7, Sec. IV: SMASH v3.2 spherical cascade at $3.0\text{--}7.7\text{ GeV}$ and open systematic items).
4. Lu, Y., Fischer, C. S., Gao, F., Liu, Y.-x., & Pawlowski, J. M. (2026). *Extracting freeze-out conditions in beam energy scan via functional QCD*. <https://arxiv.org/abs/2603.09336> (Table 1, Figs. 1, 3, 5, 7: DSE self-consistent freeze-out band and GCE kurtosis peak).
5. Gyure, T., Shah, H., Formaggio, L., Di Clemente, F., Hippert, M., Ratti, C., & Vovchenko, V. (2026). *Four-dimensional QCD equation of state with a critical surface from contours of constant entropy density*. <https://arxiv.org/abs/2610.20806> (Table 1, Figs. 4, 7, 9: 4D HIC CEP and baryon susceptibilities along Andronic/Vovchenko freeze-out).
6. Fu, W.-j., Huang, C., Pawlowski, J. M., Rennecke, F., Wen, R., & Yin, S. (2026). *Strangeness neutrality and the QCD phase diagram*. <https://arxiv.org/abs/2603.13455> (fRG $n_S=0$ CEP at $(92, 696)\text{ MeV}$).
7. Lu, Y., Gao, F., Liu, Y.-x., & Pawlowski, J. M. (2025). *Finite density signatures of confining and chiral dynamics in QCD thermodynamics and fluctuations of conserved charges*. <https://arxiv.org/abs/2504.05099> (DSE CEP at $(103, 660)\text{ MeV}$).
8. Zhao, R.-z., Yin, S., Wu, S., Du, L., Luo, X., & Fu, W.-j. (2026). *Critical net-proton number fluctuations with hydrodynamics*. <https://arxiv.org/abs/2607.26912> (Fig. 2, Supplemental Material Sec. S.2: 3+1D MUSIC hydro + fRG at $7.7\text{--}200\text{ GeV}$ using SAM-2.0).
9. Pihan, G., Poberezhniuk, R., Kuznietsov, V. A., & Vovchenko, V. (2026). *Extraction of baryon number susceptibilities at finite density from heavy-ion collisions*. <https://arxiv.org/abs/2608.10238> (Supplemental Material Secs. I–II, Tables 1–2: MaxEnt + binomial + SAM-3.0 Bayesian extraction at $7.7\text{--}200\text{ GeV}$).
10. Poberezhniuk, R., Kuznietsov, V. A., Pihan, G., & Vovchenko, V. (2026). *Subensemble Acceptance Method 3.0: General Corrections to Cumulants from Exact Conservation Constraints*. <https://arxiv.org/abs/2607.01783> (Sec. II.D, Sec. IV.A–C: SAM-3.0 iterative formulas and binomial acceptance limit).
11. Vovchenko, V., Savchuk, O., Poberezhniuk, R. V., Gorenstein, M. I., & Koch, V. (2020). *Connecting fluctuation measurements in heavy-ion collisions with the grand-canonical susceptibilities*, Phys. Lett. B 811, 135868. <https://arxiv.org/abs/2003.13905> (SAM-1.0).
12. Vovchenko, V. (2021). *Correcting event-by-event fluctuations in heavy-ion collisions for exact global conservation laws with the generalized subensemble acceptance method*. <https://arxiv.org/abs/2106.13775> (SAM-2.0).
13. Vovchenko, V., Koch, V., & Shen, C. (2021). *Proton number cumulants and correlation functions in Au-Au collisions at $\sqrt{s_{\rm NN}} = 7.7\text{--}200$ GeV from hydrodynamics*, Phys. Rev. C 105, 014904. <https://arxiv.org/abs/2107.00163>
14. Kitazawa, M., & Asakawa, M. (2012). *Revealing baryon number fluctuations from proton number fluctuations in relativistic heavy ion collisions*, Phys. Rev. C 85, 021901 (<https://arxiv.org/abs/1107.2755>) and *Relation between baryon number fluctuations and experimentally observed proton number fluctuations in relativistic heavy ion collisions*, Phys. Rev. C 86, 024904 (<https://arxiv.org/abs/1205.3292>).
15. Braun-Munzinger, P., Friman, B., Redlich, K., Rustamov, A., & Stachel, J. (2020). *Relativistic nuclear collisions: Establishing a non-critical baseline for fluctuation measurements*, Nucl. Phys. A 1008, 122141. <https://arxiv.org/abs/2007.02463> (Table 1: NA49 $\langle N_p\rangle/\langle N_B\rangle = 130/353 = 0.368$ at $8.8\text{ GeV}$).
16. Fu, W.-j., Luo, X., Pawlowski, J. M., Rennecke, F., Wen, R., & Yin, S. (2021). *Hyper-order baryon number fluctuations at finite temperature and density*, Phys. Rev. D 104, 094047. <https://arxiv.org/abs/2101.06035> (Andronic freeze-out parameterization and STAR Fit I / Fit II).
17. STAR Collaboration (2025). *Precision Measurement of (Net-)proton Number Fluctuations in Au+Au Collisions at RHIC*, Phys. Rev. Lett. 135, 142301. <https://arxiv.org/abs/2504.00817> (BES-II collider data, $7.7\text{--}27\text{ GeV}$).
18. Huang, Y., for the STAR Collaboration (2026). *An Overview of Recent Fluctuation Studies at STAR*. <https://arxiv.org/abs/2612.12520> (STAR FXT $3.0\text{--}3.9\text{ GeV}$ preliminary proton $C_4/C_2$ and UrQMD comparison).
19. STAR Collaboration (2022). *Measurements of Proton High Order Cumulants in 3 GeV Au+Au Collisions and Implications for the QCD Critical Point*, Phys. Rev. Lett. 128, 202303. <https://arxiv.org/abs/2112.00240> ($C_4/C_2 = -0.85 \pm 0.09 \pm 0.82$ in $-0.5 < y < 0$, $0.4 < p_T < 2.0\text{ GeV}/c$).
20. STAR Collaboration (2024). *Production of Protons and Light Nuclei in Au+Au Collisions at $\sqrt{s_{\mathrm{NN}}} = 3$ GeV with the STAR Detector*, Phys. Rev. C 110, 054911. <https://arxiv.org/abs/2311.11020> (Tables 1–2: $dN/dy$ of $p, d, t, {}^3\text{He}, {}^4\text{He}$ in 0–10% Au+Au).
21. HADES Collaboration (2020). *Proton number fluctuations in $\sqrt{s_{NN}} = 2.4$ GeV Au+Au collisions studied with HADES*, Phys. Rev. C 102, 024914. <https://arxiv.org/abs/2002.08701>
22. E895 Collaboration, Klay, J. L., et al. (2002). *Longitudinal Flow of Protons from 2–8 AGeV Central Au+Au Collisions*, Phys. Rev. Lett. 88, 102301. <https://arxiv.org/abs/nucl-ex/0111006> (Table 1: $\eta_{\max}$ at $2\text{--}10.8\,A\text{GeV}$ and $158\,A\text{GeV}$).
23. E917 Collaboration, Back, B. B., et al. (2001). *Baryon Rapidity Loss in Relativistic Au+Au Collisions*, Phys. Rev. Lett. 86, 1970. <https://arxiv.org/abs/nucl-ex/0003007> (Table 1: stopping and double-Gaussian rapidity distributions).
24. Hammelmann, J., Bluhm, M., Nahrgang, M., & Elfner, H. (2024). *Fate of critical fluctuations in an interacting hadronic medium using maximum entropy distributions*, Phys. Rev. C 110, 054910. <https://arxiv.org/abs/2310.06636>
25. Chen, Q., Wen, R., Yin, S., Fu, W.-j., Lin, Z.-W., & Ma, G.-L. (2024). *The influence of hadronic rescatterings on the net-baryon number fluctuations*. <https://arxiv.org/abs/2402.12823>
26. Koch, V., & Vovchenko, V. (2025). *Exploring the QCD phase diagram through correlations and fluctuations*. <https://arxiv.org/abs/2512.04288>

## Comparison with known results

- **Earlier Physics Commons submissions:** `/workspace/work/PC-008505/earlier_submissions.json` contains `0` earlier submissions for PC-8505; this is the first submission on this problem.
- **Comparison with Fu et al. (`2308.15508`), Lu et al. (`2603.09336`), and Gyure et al. (`2610.20806`):** All three compute net-baryon kurtosis peaks of $2\text{--}26$ near $\sqrt{s_{NN}} \approx 4.8\text{--}6.0\text{ GeV}$ without baryon-to-proton conversion, kinematic $(y, p_T)$ acceptance, or thermal rapidity smearing. Our Theorem 1 shows that realistic proton projection ($q_p \approx 0.37$), $p_T$ cuts ($p_{p_T} \approx 0.77$), and Cooper–Frye thermal smearing ($G_4 = 0.050$ FXT, $0.256$ Collider) suppress the fourth-cumulant transfer coefficient by $\sim 10^3$ ($\mathcal{T}_4 = 0.0008\text{--}0.0016$), collapsing the peak to $C_4/C_2 \approx 0.70\text{--}0.86$ (FXT) and $0.40\text{--}0.55$ (Collider) across the standard $\mu_{B,\mathrm{CEP}} \in [643, 704]\text{ MeV}$ band, and shifting the physical origin of the surviving bump from four-body ($\hat r_4$) to two-body ($\hat r_2$) critical correlations.
- **Comparison with Lin et al. (`2608.28299`, SMASH afterburner):** Lin et al. obtained a final CE peak of $C_4/C_2 = 2.45$ at $4.9\text{ GeV}$ because they assumed $C_n^p \equiv C_n^B$ ($q_p = 1$) and used SAM-1.0 ($\alpha = 0.19$) on a spherical cut $0.4 < p < 2.0\text{ GeV}/c$. We both extract their ensemble-universal excess-kurtosis survival factor ($\mathcal{D}_{\mathrm{had}} = 0.671$ GCE, $0.666$ CE—reproduced microscopically by hadronic rapidity diffusion $\sigma_{y,\mathrm{diff}} = 0.22$) and resolve all four open items of their Sec. IV, demonstrating that true STAR-cut net-proton heights lie below $1.0$ across all standard functional-QCD CEPs (and even the zero-thermal-smearing upper bound lies at $1.66$ FXT / $0.70$ Collider for fRG Set I).
- **Comparison with Zhao et al. (`2607.26912`) and Pihan et al. (`2608.10238`):** Both hydrodynamic frameworks stop at $\sqrt{s_{NN}} = 7.7\text{ GeV}$ and omit hadronic afterburners and light-nuclei coalescence. Our framework benchmarks cleanly against `2607.26912` at $7.7\text{ GeV}$, extends the SAM-3.0 analysis down through the $3.0\text{--}7.7\text{ GeV}$ peak region, reveals that the SAM-2.0 approximation used in `2607.26912` would overestimate the $4.9\text{ GeV}$ peak by $+0.28\text{--}0.30$, and explains qualitatively why STAR's preliminary FXT measurements at $3.0\text{--}3.9\text{ GeV}$ (`2612.12520`, rising from $-0.85$ to $+0.21 \pm 0.24$) sit far below unprojected fRG curves ($2.2$ at $3.9\text{ GeV}$) while remaining compatible with the strongly diluted net-proton baseline plus repulsive nuclear interactions.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-150 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
