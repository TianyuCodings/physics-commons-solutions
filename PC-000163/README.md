# PC-163: Origin of the Koide relation among charged-lepton pole masses

# Radiative Corrections, Dispersive Positivity Bounds, and Dynamical Obstructions for High-Scale Origins of the Charged-Lepton Koide Relation

## Result

We establish four rigorous quantitative results governing the radiative link between a high-scale charged-lepton Koide relation $Q(\Lambda) = 2/3$ and the measured physical pole-mass ratio $Q^{\text{pole}} = (m_e + m_\mu + m_\tau)/(\sqrt{m_e} + \sqrt{m_\mu} + \sqrt{m_\tau})^2$:

1. **UV-Finite Two-Loop Dispersive Vacuum-Polarization Theorem, Certified Hadronic Positivity Bounds, and Multi-Loop Trajectory $Q_{\overline{\text{MS}}}(\mu)$ (PDG 2024):**
   - With PDG 2024 charged-lepton pole masses ($m_e = 0.51099895000(15)\text{ MeV}$, $m_\mu = 105.6583755(23)\text{ MeV}$, $m_\tau = 1776.93(9)\text{ MeV}$),
     $$
     Q^{\text{pole}} = 0.6666644634 \pm 0.0000050810, \qquad \frac{Q^{\text{pole}} - 2/3}{2/3} = (-3.3049 \pm 7.6215)\times 10^{-6} \quad (-0.43\sigma),
     $$
     corresponding to $m_\tau^{\text{Koide}} = 1776.96903\text{ MeV}$ ($+0.0390\text{ MeV} = +0.43\sigma$).
   - We derive an exact UV-finite, renormalization-scale-independent 2-loop dispersion integral for the fermionic/hadronic vacuum-polarization (VP) shift to any lepton mass ratio $\ln[\bar m_a(\mu)/\bar m_b(\mu)] - \ln(M_a/M_b)$ with a strictly positive kernel $K_{\text{mass}}(s; M_a, M_b) > 0$. Cross-checked against exact 2-loop analytical formulas (Bekavac et al. 2007, Marquard et al. 2016, Martin 2019) on all leptonic loops to $< 10^{-11}$, this kernel admits **model-independent optical-theorem positivity sandwich bounds** using $R_{\text{had}}(s) \ge 0$ and four KNT19 dispersion moments below $\sqrt{s} = 11.199\text{ GeV}$ ($a_e^{\text{had}}, a_\mu^{\text{had}}, a_\tau^{\text{had}}, \Delta\alpha_{\text{had}}^{(5)}(M_Z^2)$), strictly certified on a 5,000-point grid:
     $$
     \Delta_{\text{had}}^{(2)}\ln\frac{\bar m_\tau}{\bar m_\mu} = \left(2.3232 \pm 0.0438_{\text{pos}} \pm 0.0164_{\text{exp}}\right)\times 10^{-5}, \qquad
     \Delta_{\text{had}}^{(2)}\ln\frac{\bar m_\mu}{\bar m_e} = \left(8.594 \pm 0.085_{\text{pos}} \pm 0.068_{\text{exp}}\right)\times 10^{-7},
     $$
     yielding a total hadronic VP Koide shift $\Delta_{\text{had}}^{(2)}\ln Q = (+3.507 \pm 0.066_{\text{pos}} \pm 0.025_{\text{exp}})\times 10^{-6}$ ($+0.460\sigma$ of PDG 2024; $\sim 3\text{--}5\sigma$ at future $\sigma(m_\tau) \sim 0.01\text{ MeV}$ facilities). Shifting low-energy $R_{\text{had}}(s)$ near $m_\rho$ by $\Delta a_\mu^{\text{had}} = +20\times 10^{-10}$ (the BMW/WP25 lattice vs. $e^+e^-$ discrepancy) shifts $\Delta_{\text{had}}^{(2)}\ln Q$ by only $+7.67\times 10^{-8}$ ($+0.010\sigma$), proving complete robustness against the $(g-2)_\mu$ HVP tension.
   - Combining 1- and 2-loop photonic QED, 2-loop leptonic and dispersive hadronic VP, 3-loop RG resummation, flavor-universal electroweak matching at $M_Z$ (flavor breaking bounded by $\mathcal{O}(y_\tau^2/(16\pi^2)) = 6.25\times 10^{-7}$, $|\Delta_{\text{EW}}\ln Q| < 1.9\times 10^{-7}$), and 2-loop SM RGE running to $M_{\text{Pl}}$ gives
     $$
     Q_{\overline{\text{MS}}}(M_Z) = 0.66782635, \qquad \frac{Q_{\overline{\text{MS}}}(M_Z) - Q^{\text{pole}}}{Q^{\text{pole}}} = +1.74283\times 10^{-3} \quad (+228.7\sigma),
     $$
     rising by a further $+4.678\times 10^{-6}$ ($+0.61\sigma$) at $\mu = 10^{16}\text{ GeV}$ and $+5.580\times 10^{-6}$ ($+0.73\sigma$) at $M_{\text{Pl}} = 1.22\times 10^{19}\text{ GeV}$. The exact two-interval effective QED couplings are $\bar\alpha_{e\mu}^{-1} = 136.584$ (weight $14.20\%$) and $\bar\alpha_{\mu\tau}^{-1} = 135.264$ (weight $85.80\%$), giving a linear-weighted overall $(\bar\alpha_{\text{eff}}^{\text{QED}})^{-1} = 135.450$. This resolves two systematic biases in the literature: **Bias 1** ($+1.488\times 10^{-4} = +19.53\sigma$) in all fixed-$\alpha(M_Z)$ 1-loop Arason-based Koide/Sumino analyses, and **Bias 2** ($+3.84\times 10^{-6} = +0.50\sigma$ vs. `SMDR`/`AHS25`, $+2.15\times 10^{-6} = +0.28\sigma$ vs. `HZ20`, alongside a $\pm 0.09\%$ low-scale truncation error on $m_e(M_Z)$) from matching $M_e, M_\mu$ perturbatively at $Q = m_c$ with massless $u,d,s$ quarks.

2. **Exact Sequential-EFT Running, Matter-Independent Gauge-Splitting Theorem, and Phenomenological Obstruction in Sumino's Non-SUSY $U(3)_F$ Mechanism (`arXiv:0812.2090`, `0812.2103`, `1007.4739`):**
   - For any fundamental/antifundamental $U(3)_F$ matter content under sequential breaking $SU(3)_F\times U(1)_F \xrightarrow{M_3} SU(2)_{12}\times U(1)_{12} \xrightarrow{M_2} U(1)_1 \xrightarrow{M_1} \emptyset$ ($M_3:M_2:M_1 = 58.97:14.38:1$), pure Yang–Mills self-interactions enforce the **matter-independent splitting theorem** $b_{U(1)_F} - b_{SU(3)_F} = +11$ ($\mu > M_3$) and $b_{U(1)_{12}} - b_{SU(2)_{12}} = +22/3$ ($M_2 < \mu < M_3$), inducing an irreducible $\alpha_3(M_3)/\alpha_0(M_3) \simeq 1.155$ universality violation for Sumino's EFT cutoff $\Lambda = 17 M_3$.
   - Sequential EFT matching $\alpha_{U(1)_{12}}^{-1}(M_3) = \frac{2}{3}\alpha_0^{-1} + \frac{1}{3}\alpha_3^{-1}$ and $\alpha_{U(1)_1}^{-1}(M_2) = \frac{1}{2}\alpha_{SU(2)}^{-1} + \frac{1}{2}\alpha_{U(1)_{12}}^{-1}$ is verified against exact $9\times 9$ gauge-boson mass-matrix diagonalization (matching to $10^{-14}$ at $g_0 = g_3$ and leaving a finite threshold remainder $\le 0.30\%$ for $|g_0/g_3 - 1| \le 0.15$).
   - Embedding Sumino's $SU(2)_L \times U(3)_F$ unification ($\alpha_F(\Lambda) = \alpha_2^{\text{SM}}(\Lambda)$) into exact 2-loop SM running and exact QED+HVP shifts yields sharp, testable predictions for the quark+lepton $U(3)_F$ model ($n_W = 15$ Weyl triplets). At Sumino's EFT hierarchy $\Lambda = 17 M_3$ with light flavon components ($n_s = (3,2,1)$), $M_{11} = 1.90\text{ TeV}$ ($2\sigma$ PDG 2024 window: $1.05\text{--}3.47\text{ TeV}$, $M_{12} = 19.4\text{ TeV}$); including mandatory $[SU(3)_F]^3$ anomaly-cancelling mirror fermions at $M_3$ ($n_W^{\text{UV}} = 30$ on $[M_3, 17M_3]$) collapses $M_{11}$ to $0.02\text{ TeV}$ ($2\sigma$: $0.01\text{--}0.04\text{ TeV}$). Both are decisively excluded by ATLAS Run 2 $pp\to Z'\to e^+e^-$ (`arXiv:1903.06248`, where $A_1^1$ has $21.61\times$ larger $u\bar u$ and $16.76\times$ larger $d\bar d$ partonic $\sigma\cdot\mathrm{BR}$ than $Z'_{\text{SSM}}$) and $K^+\to\pi^+e^-\mu^+$ ($M_{12} > 52\text{ TeV}, M_{11} > 5.1\text{ TeV}$ in `1007.4739`). Only abandoning the $\Lambda/M_3 \approx 17$ EFT hierarchy ($\Lambda \approx M_3$, giving $M_{11} = 4.97\text{ TeV}$, $2\sigma$: $2.74\text{--}9.10\text{ TeV}$) or making $U(3)_F$ strictly leptophilic ($n_W = 3$, raising $M_{11}$ to $17.5\text{--}249\text{ TeV}$ at the cost of heavy anomaly-cancelling $SU(2)_L$ doublets) survives present direct searches.

3. **One-Loop Coleman–Weinberg Gauge-Potential Obstruction and Strictly $\mu$-Independent Irreducible Bound in Non-SUSY Sumino Models:**
   - The Landau-gauge 1-loop $U(3)_F$ gauge Coleman–Weinberg potential $V_{\text{CW}}^{\text{gauge}}(\Phi; \mu) = \frac{3}{64\pi^2}\sum_{i,j} M_{ij}^4[\ln(M_{ij}^2/\mu^2) - 5/6]$ enters with prefactor $\frac{3}{4}\alpha_F^2 \simeq 6.54\times 10^{-4}$ (no $1/\pi$ suppression).
   - At Sumino's proposed scale $\mu = \Lambda = 17 M_3$ (`0812.2103` Sec. 6), setting $\varepsilon_{\Phi 2}(\Lambda) = 0$ via $SU(9)\times U(1)$ does **not** eliminate radiative destabilization: the uncancelled gauge logarithms generate an effective quartic $\varepsilon_{\Phi 2}^{\text{eff}} = -5.932\times 10^{-3}$, shifting $Q$ directly by $+1.996\times 10^{-4}/\varepsilon_{K1}$ ($+26.2\sigma/\varepsilon_{K1}$) in Sumino's $V_{K1} = \varepsilon_{K1}|\Phi^\alpha X_0^{\alpha\beta}\Phi^\beta|^2$ (or $+7.986\times 10^{-4}/\lambda_K = +104.8\sigma/\lambda_K$ in Koide's $V_K = \lambda_K f^2$), and violating Sumino's spectrum hierarchy $|\varepsilon_{\Phi 2}/\varepsilon_{\Phi 3}| \approx 6\times 10^{-3}$, $\varepsilon_{\Phi 3}/\varepsilon_{K1} \lesssim 10^{-3}$ unless $\varepsilon_{K1}$ is driven deeply non-perturbative ($\varepsilon_{K1} \gg 4\pi$).
   - **Strictly $\mu$-Independent, Counterterm-Independent Irreducible Theorem:** Because all renormalizable ($\dim \le 4$) $U(3)_F\times O(3)$-invariant polynomial operators on diagonal real $\Phi = \mathrm{diag}(v_1,v_2,v_3)$ have gradients lying strictly in $\mathrm{span}\{v, v^3\} \subset \mathbb{R}^3$, projecting the vacuum stationarity equation onto the unique orthogonal unit vector $u_\perp \propto v_K \times v_K^3$ annihilates both every renormalizable polynomial counterterm ($m^2, \lambda, \varepsilon_{\Phi 2}, \varepsilon_{\Phi 3}$) and the entire $\ln\mu^2$-dependence of $\nabla V_{\text{CW}}^{\text{gauge}}$ identically. This yields an exact, $\mu$-independent, counterterm-independent irreducible Koide shift (confirmed to $< 0.02\%$ by full 3D nonlinear minimization):
     $$
     \left(\frac{\delta Q}{Q}\right)_{\text{CW}}^{\text{irred}} = +\frac{5.0662\times 10^{-7}}{\varepsilon_{K1}} \;\;(\text{Sumino } V_{K1}), \qquad
     \left(\frac{\delta Q}{Q}\right)_{\text{CW}}^{\text{irred}} = +\frac{2.0265\times 10^{-6}}{\lambda_K} \;\;(\text{Koide } V_K).
     $$

4. **Four Quantitative Obstructions in SUSY Inverted-Hierarchy Models (`arXiv:1203.2028`, `1805.09533`, `1809.00425`) and General SUSY UV Scenarios:**
   - **Standard-normalization coupling & sequential SUSY EFT running:** Resolving a factor-of-2 generator normalization discrepancy between `1203.2028` Eqs. (2.1)–(2.3) and Eqs. (3.15)/(4.1)/(4.4), the physical coupling in standard $\mathrm{tr}(T^a T^b) = \frac{1}{2}\delta^{ab}$ normalization at $\zeta = 7/4$ is $\alpha_F^{\text{std}} = 3\zeta\alpha_{\text{eff}} = 0.03876$ ($g_F = 0.6979$). With exact SUSY splitting $b_{U(1)_F} - b_{SU(3)_F} = +9$, $b_{U(1)_{23}} - b_{SU(2)_{23}} = +6$, sequential running across $M_{11}:M_{22}:M_{33} = 58.97:14.38:1$ (even with $\Lambda = M_{11}$, zero UV running) shifts $\Delta\ln Q$ at fixed $\zeta = 7/4$ by $+2.06\times 10^{-5}$ ($+2.7\sigma$, minimal leptons), $+1.81\times 10^{-4}$ ($+23.8\sigma$, quarks+leptons), and $+3.01\times 10^{-4}$ ($+39.5\sigma$, full Table 1 light fields).
   - **Universal 2-loop MSSM $\tan\beta$ bound (applicable to *any* SUSY Koide model):** Integrating 2-loop MSSM RGEs from $M_{\text{SUSY}} = 3\text{ TeV}$ to $\Lambda$ (cross-checked to $0.4\text{--}1.6\%$ against `AHS25` Table 5 at $M_{\text{GUT}}$) shows that $y_\tau^2 \propto (1 + \tan^2\beta)$ adds **constructively** with QED, requiring $|\Delta\ln Q_{\text{MSSM}}| \le 2\sigma_{\text{exp}}$ to satisfy $\tan\beta \le 3.78$ ($\Lambda = 10^5\text{ GeV}$), $\tan\beta \le 2.90$ ($10^6\text{ GeV}$), $\tan\beta \le 1.74$ ($10^{10}\text{ GeV}$), and $\tan\beta \le 1.18$ ($M_{\text{GUT}} = 2\times 10^{16}\text{ GeV}$)—in severe tension with the $125\text{ GeV}$ MSSM Higgs mass for high-scale SUSY flavor models unless $\zeta$ is tuned upward away from $7/4$.
   - **Exact $Q(\Lambda)=2/3$ vs. $\kappa(\Lambda)=1/486$ incompatibility (`1805.09533`):** At $\zeta_*^{(Q)} = 1.74773$ (where $Q(\Lambda) = 2/3$ holds with exact dispersive QED+HVP), the off-diagonal family gauge bosons leave an uncompensated $+1.286\%$ shift in $m_e(\Lambda)/m_\tau(\Lambda)$, driving $\kappa(\Lambda) = \sqrt{m_e m_\mu m_\tau}/(\sum\sqrt{m_i})^3$ from $\kappa^{\text{pole}} = 0.00206323$ ($+0.273\%, +78.2\sigma$ above $1/486$) to $\kappa(\Lambda) = 0.00207537$ ($+0.863\%, +247.1\sigma$ above $1/486$—**$3.16\times$ worse**). Conversely, enforcing $\kappa(\Lambda) = 1/486$ requires $\zeta_*^{(\kappa)} = 1.05502$, which breaks $Q(\Lambda) = 2/3$ by $+6.905\times 10^{-4}$ ($+90.6\sigma$).
   - **Updated Belle II 2024 $\tau$-universality bound:** Belle II (`arXiv:2405.14625`) measures $|g_\mu/g_e|_\tau = 0.9974 \pm 0.0019$ ($-1.37\sigma$ below unity), eliminating the 2010 $+1\sigma$ positive excess ($1.0017 \pm 0.0016$) cited in `1203.2028` and setting a purely leptonic 95% CL lower bound $v_\Psi > 0.60\text{ TeV}$ ($M_{33} > 0.61\text{ TeV}$).
   - **Comparison with Rivero (`arXiv:2606.10060`):** Our 2-loop SM RGE independently confirms Rivero's inverse down-quark relation $K^{-1}(d,s,b) = 2/3$ crossing at $\mu = 263.8\text{ TeV}$ (within `SMDR`/`AHS25`'s $10\text{--}280\text{ TeV}$ range), highlighting that $K^{-1}(d,s,b)$ improves toward the UV under $y_t^2$ running whereas $K(e,\mu,\tau)$ monotonically worsens from $M_e$ to $M_{\text{Pl}}$ by $+229.4\sigma$ total.

## Claim

partial result

## Which open part

The problem asks whether an independently testable feature of lepton mass generation accounts for the numerical agreement $Q^{\text{pole}} \approx 2/3$, specifically noting that *"a dynamical explanation needs to account for the effect of radiative corrections on the relation between masses defined at a high scale and those measured experimentally."*

This submission resolves the **radiative-correction and dynamical-cancellation half** of PC-000163 at precision far beyond the existing literature:
1. It determines the exact multi-loop QED + model-independent dispersive hadronic VP + electroweak + 2-loop SM radiative map between pole masses and high-scale $\overline{\text{MS}}$ Yukawa couplings up to $M_{\text{Pl}}$, eliminating the $+19.5\sigma$ fixed-$\alpha(M_Z)$ bias present across 2006–2026 Koide/Sumino papers and the $+0.50\sigma$ perturbative-$u,d,s$ bias (and $0.09\%$ $m_e$ truncation error) in `SMDR`-based tables.
2. It supplies the previously missing sequential-EFT gauge running, 1-loop Coleman–Weinberg effective-potential obstruction, MSSM $\tan\beta$ running bounds, and $\kappa$-compatibility tests for the two concrete dynamical radiative-cancellation mechanisms in the literature (Sumino's non-SUSY $U(3)_F$ model and Koide–Yamashita's SUSY inverted-hierarchy $U(3)_F$ model), establishing sharp quantitative no-go and falsifiability boundaries on both.

What remains **explicitly open** is whether an undiscovered ultraviolet/infrared mechanism (e.g., an anomaly-free leptophilic gauge extension with protected scalar potential, or a non-perturbative/composite IR origin of lepton pole masses) generates the tree-level Koide angle and spectrum from first principles without fine-tuning.

## Derivation

### 1. Exact Log-Sensitivity Geometry and Two-Interval Decomposition

Differentiating $\ln Q = \ln(\sum_i m_i) - 2\ln(\sum_i \sqrt{m_i})$ with respect to $\ln m_i$ yields the exact first-order weights
$$
w_i \equiv \frac{\partial \ln Q}{\partial \ln m_i} = \frac{m_i}{\sum_j m_j} - \frac{\sqrt{m_i}}{\sum_j \sqrt{m_j}}, \qquad \sum_{i=1}^3 w_i = 0.
$$
Evaluated at the PDG 2024 pole masses (`arXiv:2510.01312` Eq. (2.2)),
$$
w_e = -0.0131787866, \qquad w_\mu = -0.1372968166, \qquad w_\tau = +0.1504756032.
$$
Because $\sum_i w_i = 0$, any flavor-universal multiplicative rescaling $m_i \to c\, m_i$ leaves $Q$ strictly invariant, and any flavor-dependent multiplicative shift $m_i \to m_i e^{\delta_i}$ produces
$$
\Delta\ln Q = w_\tau (\delta_\tau - \delta_\mu) + (-w_e)(\delta_\mu - \delta_e) + \mathcal{O}(\delta^2).
$$
In particular, for a 1-loop QED-like logarithmic shift $\delta_i = +\frac{3\alpha}{4\pi}\ln(m_i^2/\mu^2)$, the leading-order shift splits cleanly across the two physical mass intervals $[M_e, M_\mu]$ and $[M_\mu, M_\tau]$:
$$
\Delta\ln Q = \frac{3\alpha}{2\pi} A_{\text{tot}}, \qquad
A_{\text{tot}} \equiv \sum_{i=1}^3 w_i \ln m_i = \underbrace{(-w_e)\ln\frac{M_\mu}{M_e}}_{A_{e\mu} = 0.070264\;(14.20\%)} + \underbrace{w_\tau\ln\frac{M_\tau}{M_\mu}}_{A_{\mu\tau} = 0.424707\;(85.80\%)} = 0.494971.
$$
Thus $85.80\%$ of the radiative Koide shift originates in the interval $[M_\mu, M_\tau]$ (precisely where non-perturbative hadronic vacuum polarization around $m_\rho, m_\omega, m_\phi$ is active) and $14.20\%$ originates in $[M_e, M_\mu]$. The experimental PDG 2024 uncertainty is dominated entirely by $\sigma(m_\tau) = 0.09\text{ MeV}$, giving $\sigma(\Delta\ln Q) = w_\tau \sigma(m_\tau)/m_\tau = 7.62146\times 10^{-6}$.

---

### 2. Exact UV-Finite Two-Loop Dispersive Vacuum-Polarization Theorem & Model-Independent Hadronic Positivity Bounds

#### 2.1 Derivation of the UV-Finite Dispersion Kernel $K_{\text{mass}}(s; M_a, M_b)$

In 2-loop QED, inserting a vacuum-polarization bubble $\Pi_{\text{ren}}(q^2) = \Pi(q^2) - \Pi(0)$ (renormalized on-shell at $q^2 = 0$ so that the fine-structure constant is $\alpha_0 = \alpha(0) = 1/137.035999178$) into the 1-loop lepton self-energy shifts the pole mass of a lepton of mass $M$ via the Källén–Lehmann spectral representation
$$
\Pi_{\text{ren}}(q^2) = \frac{\alpha_0}{3\pi}\, q^2 \int_{s_{\text{th}}}^\infty \frac{ds}{s}\,\frac{R(s)}{s - q^2 - i0^+},
$$
where $R(s) \equiv \sigma(e^+e^- \to \text{states})/\sigma_{\text{pt}}(s) \ge 0$ by the optical theorem. Replacing the massless photon propagator $1/q^2$ by the massive vector propagator $1/(q^2 - s)$ of mass $\sqrt{s}$ inside the 1-loop self-energy in $d = 4 - 2\epsilon$ dimensions gives the bare on-shell-to-$\overline{\text{MS}}$ shift for a single lepton $M$:
$$
\left.\frac{\bar m(\mu) - M}{M}\right|_{\text{VP}}^{(2)} = -\frac{1}{12}\left(\frac{\alpha_0}{\pi}\right)^2 \int_{s_{\text{th}}}^\infty \frac{ds}{s}\,R(s) \left[ \frac{3}{\epsilon} + 3\ln\frac{\mu^2}{M^2} + K_{\text{raw}}\!\left(\frac{s}{M^2}\right) \right] - \text{UV counterterms},
$$
where the finite 1-loop massive-photon self-energy kernel is
$$
K_{\text{raw}}(x) = -1 - 2\int_0^1 du\,(1 + u)\ln\!\left[u^2 + (1 - u)x\right].
$$
For $x > 0$, elementary integration yields the closed-form analytic expression
$$
K_{\text{raw}}(x) = 4 + x - \frac{x^2}{2}\ln x + \left(\frac{x^3}{2} - x^2 - 4x\right) J(x),
$$
with $J(x) = \frac{1}{a}[\arctan\frac{1-x/2}{a} + \arctan\frac{x/2}{a}]$ ($a = \frac{1}{2}\sqrt{x(4-x)}$) for $0 < x < 4$, $K_{\text{raw}}(4) = 8 - 16\ln 2$, and $J(x) = \frac{1}{2b}\ln\!\left(\frac{r_2-1}{r_1-1}\frac{r_1}{r_2}\right)$ ($b = \frac{1}{2}\sqrt{x(x-4)}$, $r_{1,2} = \frac{x}{2} \mp b$) for $x > 4$. Its asymptotic behaviors are:
- Light states ($x = s/M^2 \to 0$): $K_{\text{raw}}(x) = 4 - \pi\sqrt{x} + \mathcal{O}(x\ln x)$.
- Heavy states ($x = s/M^2 \to \infty$): $K_{\text{raw}}(x) = -3\ln x + \frac{5}{2} - \frac{2}{x}\left(\ln x + \frac{1}{2}\right) + \mathcal{O}\!\left(\frac{\ln x}{x^2}\right)$.

**Theorem (UV Finiteness, Scale Independence, Positivity, and Heavy Decoupling):** Taking the difference between two charged leptons of pole masses $M_a > M_b$ cancels the $1/\epsilon$ pole, the $\ln\mu^2$ dependence, and the leading $-3\ln s$ large-$s$ behavior **identically**, leaving a strictly UV-finite, $\mu$-independent dispersion integral:
$$
\Delta_{\text{VP}}^{(2)}\ln\frac{\bar m_a(\mu)}{\bar m_b(\mu)} \equiv \left[\ln\frac{\bar m_a(\mu)}{\bar m_b(\mu)} - \ln\frac{M_a}{M_b}\right]_{\text{VP}}^{(2)} = \int_{s_{\text{th}}}^\infty \frac{ds}{s}\,R(s)\,K_{\text{mass}}(s; M_a, M_b),
$$
with
$$
K_{\text{mass}}(s; M_a, M_b) = -\frac{1}{12}\left(\frac{\alpha_0}{\pi}\right)^2 \left[ K_{\text{raw}}\!\left(\frac{s}{M_a^2}\right) - K_{\text{raw}}\!\left(\frac{s}{M_b^2}\right) - 3\ln\frac{M_a^2}{M_b^2} \right].
$$
Because $\frac{d}{dx}[K_{\text{raw}}(x) + 3\ln x] = \frac{3}{x} - 2\int_0^1 \frac{(1+u)(1-u)}{u^2+(1-u)x}\,du > 0$ for all $x > 0$ (since $2\int_0^1 (1-u^2)du = \frac{4}{3} < 3$), the function $x \mapsto K_{\text{raw}}(x) + 3\ln x$ is strictly increasing on $(0,\infty)$. Hence for $M_a > M_b$ ($s/M_a^2 < s/M_b^2$), $K_{\text{mass}}(s; M_a, M_b) > 0$ strictly for all $s > 0$, approaching the plateau $\frac{1}{4}(\frac{\alpha_0}{\pi})^2\ln(M_a^2/M_b^2)$ for $s \ll M_b^2$ and decoupling rapidly as $\frac{1}{6}(\frac{\alpha_0}{\pi})^2\frac{M_a^2}{s}\ln\frac{s}{M_a^2}$ for $s \gg M_a^2$.

#### 2.2 Analytical Cross-Checks Against Exact Two-Loop QED

Integrating $K_{\text{mass}}(s; M_a, M_b)$ against the free-fermion spectral function $R_{\text{free}}(s; m_f) = \sqrt{1 - 4m_f^2/s}(1 + 2m_f^2/s)\,\theta(s - 4m_f^2)$ reproduces the exact 2-loop analytical formulas of Bekavac et al. (`0708.1729`), Marquard et al. (`1606.06754`), and Martin (`1812.04100` heavy-fermion decoupling) to $< 10^{-11}$ (verified in `verify.py` Module 2a):

| Fermion loop & interval | Dispersion integral | Exact 2-loop analytic formula | Difference |
| :--- | :---: | :---: | :---: |
| $e$-loop on $[M_e, M_\mu]$ | $+5.4724170880\times 10^{-5}$ | $+5.4724174163\times 10^{-5}$ | $-3.28\times 10^{-12}$ |
| $\mu$-loop on $[M_\mu, M_\tau]$ | $+1.3494156266\times 10^{-5}$ | $+1.3494164913\times 10^{-5}$ | $-8.65\times 10^{-12}$ |
| Heavy $\tau$-loop on $[M_\mu, M_\tau]$ | $+8.1956578695\times 10^{-7}$ | $+8.1956038956\times 10^{-7}$ | $+5.40\times 10^{-12}$ |

The remaining three leptonic VP contributions are $+8.624521\times 10^{-5}$ ($e$-loop on $[M_\mu, M_\tau]$), $+8.290633\times 10^{-7}$ ($\mu$-loop on $[M_e, M_\mu]$), and $+9.604\times 10^{-9}$ ($\tau$-loop on $[M_e, M_\mu]$).

#### 2.3 Model-Independent Optical-Theorem Positivity Sandwich Bounds for Hadronic VP

Below $\sqrt{s_{\max}} = 11.199\text{ GeV}$ (covering all light mesons, $J/\psi$, $\psi'$, and $\Upsilon(1S\text{--}4S)$ resonances), KNT19 (`arXiv:1911.00367`, Table 1) reports four precision hadronic dispersion moments $O_k = \int_{s_{\text{th}}}^{s_{\max}} \frac{ds}{s}\,R_{\text{had}}(s)\,K_k(s)$:
- $a_e^{\text{had}} = (185.60 \pm 0.66)\times 10^{-14}$,
- $a_\mu^{\text{had}} = (690.71 \pm 2.42)\times 10^{-10}$,
- $a_\tau^{\text{had}} = (327.48 \pm 1.39)\times 10^{-8}$,
- $\Delta\alpha_{\text{had}}^{(5)}(M_Z^2)|_{<11.199\text{ GeV}} = (151.30 \pm 1.12)\times 10^{-4}$,

with exact kernels $K_{g-2}(s, M_\ell) = \frac{1}{3}(\frac{\alpha_0}{\pi})^2 \int_0^1 \frac{u^2(1-u)\,du}{u^2 + (1-u)s/M_\ell^2}$ and $K_{\Delta\alpha}(s) = \frac{\alpha_0}{3\pi}\frac{M_Z^2}{M_Z^2 - s}$. Because $R_{\text{had}}(s) \ge 0$ pointwise by unitarity, any vectors $c^{\text{lo}}, c^{\text{up}} \in \mathbb{R}^4$ satisfying
$$
\sum_{k=1}^4 c_k^{\text{lo}}\,\frac{K_k(s)}{O_k} \;\le\; K_{\text{mass}}(s; M_a, M_b) \;\le\; \sum_{k=1}^4 c_k^{\text{up}}\,\frac{K_k(s)}{O_k} \qquad \forall\, s \in [s_{\text{th}}, s_{\max}]
$$
provide **rigorous, model-independent sandwich bounds** $\sum_k c_k^{\text{lo}} \le \Delta_{\text{had},<11.2}^{(2)} \le \sum_k c_k^{\text{up}}$ without any parameterization of $R_{\text{had}}(s)$. Solving the row-normalized linear programs (`highs`, feasibility tolerance $10^{-10}$) and certifying zero violations on a 5,000-point logarithmic grid (with conservative $L_1$ experimental error propagation $\sum_k |c_k| \sigma(O_k)/O_k$), plus integrating 3-loop pQCD $R_{\text{pQCD}}(s)$ for $\sqrt{s} \ge 11.199\text{ GeV}$ ($N_f=5$ up to $2M_t$, $N_f=6$ above $2M_t$), yields:
- $[M_\mu, M_\tau]$ ($s_{\text{th}} = m_{\pi^0}^2$, including $\pi^0\gamma$): $[2.20819, 2.29587]\times 10^{-5}$ ($\pm 1.64\times 10^{-7}_{\text{exp}}$; on $s \ge (2m_\pi)^2$: $[2.21081, 2.29587]\times 10^{-5}$, satisfying strict subset monotonicity), plus pQCD tail $+7.1136\times 10^{-7}$ (top loop $+5.59\times 10^{-10}$) $\implies (2.32317 \pm 0.04384_{\text{pos}} \pm 0.0164_{\text{exp}})\times 10^{-5}$.
- $[M_e, M_\mu]$ ($s_{\text{th}} = m_{\pi^0}^2$): $[8.4496, 8.6188]\times 10^{-7}$ ($\pm 6.84\times 10^{-9}_{\text{exp}}$), plus pQCD tail $+5.960\times 10^{-9} \implies (8.5938 \pm 0.0846_{\text{pos}} \pm 0.0684_{\text{exp}})\times 10^{-7}$.
- Total hadronic VP shift to Koide: $\Delta_{\text{had}}^{(2)}\ln Q = (+3.5071 \pm 0.0661_{\text{pos}} \pm 0.0247_{\text{exp}})\times 10^{-6}$ ($+0.460\sigma$ of PDG 2024).

#### 2.4 Complete Three-Loop QED + Dispersive HVP + EW + Two-Loop SM Running

Adding pure photonic 1-loop ($\frac{3}{4}(\frac{\alpha_0}{\pi})\ln(M_a^2/M_b^2)$) and 2-loop $C_F^2$ ($\frac{3}{32}(\frac{\alpha_0}{\pi})^2\ln(M_a^2/M_b^2)$) terms plus 3-loop RG resummation (exact 3-loop 1-flavor QED ODE + Marquard et al. `1606.06754` Table 1 matching constants $z_3^{(0,1,2)} = (4.360230, 3.177113, -1.922148)$ on $[M_e, M_\mu]$, and 3-loop VP-chain resummation $\frac{3\alpha_0}{4\pi}\int \frac{(\Delta\alpha)^2}{1-\Delta\alpha}\,d\ln q^2 + (z_3^{(2)} - z_3^{(1)})(\frac{\alpha_0}{\pi})^3$ on $[M_\mu, M_\tau]$) yields:
- $\Delta\ln(\bar m_\mu/\bar m_e) = +0.01863799$ ($1\text{L}: +1.857651\times 10^{-2}$, $2\text{L}_{C_F^2}: +5.394\times 10^{-6}$, $2\text{L}_{\text{lep}}: +5.55628\times 10^{-5}$, $2\text{L}_{\text{had}}: +8.594\times 10^{-7}$, $3\text{L}_{\text{res}}: -3.362\times 10^{-7}$),
- $\Delta\ln(\bar m_\tau/\bar m_\mu) = +0.00996284$ ($1\text{L}: +9.833998\times 10^{-3}$, $2\text{L}_{C_F^2}: +2.855\times 10^{-6}$, $2\text{L}_{\text{lep}}: +1.00559\times 10^{-4}$, $2\text{L}_{\text{had}}: +2.32317\times 10^{-5}$, $3\text{L}_{\text{res}}: +2.193\times 10^{-6}$).

Above $M_\tau$, pure QED running is strictly flavor-universal. At the electroweak matching scale $\mu = M_Z$, Martin (`arXiv:1812.04100`, Eq. (4.3)/(4.5)) proves that 1-loop $W, Z, H$ matching $\theta_{m_f}^{(1)}$ is strictly flavor-universal up to $\mathcal{O}(y_\tau^2/(16\pi^2)) = 6.25\times 10^{-7}$, bounding $|\Delta_{\text{EW}}^{(1)}\ln Q| < 1.9\times 10^{-7}$ ($< 0.03\sigma$). Evaluating the nonlinear Koide ratio gives $Q_{\overline{\text{MS}}}(M_Z) = 0.66782635$, i.e. $(Q_{\overline{\text{MS}}}(M_Z) - Q^{\text{pole}})/Q^{\text{pole}} = +1.74283\times 10^{-3}$ ($+228.7\sigma$), including a $-3.47\times 10^{-6}$ quadratic curvature term relative to linear propagation.

Integrating the full 2-loop SM RGEs (Machacek–Vaughn / Buttazzo et al. with PDG 2024 `AHS25` Eq. (2.4) boundary values) from $M_Z$ to $M_{\text{Pl}} = 1.22\times 10^{19}\text{ GeV}$ shows a small, monotonic upward drift driven by $\beta_{y_\tau} - \beta_{y_\mu} \simeq \frac{3 y_\tau^2}{32\pi^2} > 0$:

| Scale $\mu$ [GeV] | $\Delta\ln Q_{\text{SM}}(\text{vs } M_Z)$ | Shift [$\sigma_{\text{exp}}$] | $Q_{\overline{\text{MS}}}(\mu)$ | $K^{-1}(d,s,b)$ (`2606.10060`) |
| :---: | :---: | :---: | :---: | :---: |
| $M_Z = 91.19$ | $0$ | $0.00\sigma$ | $0.6678263$ | $0.667385$ |
| $10^3$ | $+3.392\times 10^{-7}$ | $+0.04\sigma$ | $0.6678266$ | $0.667123$ |
| $10^5$ | $+1.019\times 10^{-6}$ | $+0.13\sigma$ | $0.6678270$ | $0.666735$ |
| $10^9$ | $+2.402\times 10^{-6}$ | $+0.32\sigma$ | $0.6678280$ | $0.666201$ |
| $10^{16}$ | $+4.678\times 10^{-6}$ | $+0.61\sigma$ | $0.6678295$ | $0.665623$ |
| $1.22\times 10^{19}$ | $+5.580\times 10^{-6}$ | $+0.73\sigma$ | $0.6678301$ | $0.665445$ |

Notably, $K^{-1}(d,s,b)$ crosses $2/3$ at $\mu = 263.80\text{ TeV}$ (reproducing Rivero's `2606.10060` $280\text{ TeV}$ `SMDR` crossing), running **downward** in the UV via $-\frac{3}{2}y_t^2$ in $\beta_{y_b}$, strictly opposite to the **upward** UV evolution of $Q(e,\mu,\tau)$.

---

### 3. Sequential-EFT Running and Gauge-Splitting Theorem in Sumino's Non-SUSY $U(3)_F$ Mechanism

In Sumino's model (`0812.2090`, `0812.2103`), $(\psi_L, e_R) \sim ({\bf 3}, +1) \oplus (\bar{\bf 3}, -1)$ under $U(3)_F = SU(3)_F \times U(1)_F$ with standard generator normalization $\mathrm{tr}(T^\alpha T^\beta) = \frac{1}{2}\delta^{\alpha\beta}$ ($T^0 = \frac{1}{\sqrt{6}}\mathbf{1}_3$), and $\langle\Phi\rangle = \mathrm{diag}(v_1, v_2, v_3)$ breaks $U(3)_F$ sequentially at $M_k = g_F v_k$ ($M_3:M_2:M_1 = \sqrt{m_\tau}:\sqrt{m_\mu}:\sqrt{m_e} = 58.97:14.38:1.00$):
$$
SU(3)_F \times U(1)_F \;\xrightarrow{M_3}\; SU(2)_{12} \times U(1)_{12} \;\xrightarrow{M_2}\; U(1)_1 \;\xrightarrow{M_1}\; \emptyset.
$$
With canonically normalized unbroken Abelian generators $T^0_{12} = \frac{1}{2}\mathrm{diag}(1,1,0) = \sqrt{\frac{2}{3}} T^0 + \sqrt{\frac{1}{3}} T^8$ and $T^0_1 = \frac{1}{\sqrt{2}}\mathrm{diag}(1,0,0) = \frac{1}{\sqrt{2}} T^3 + \frac{1}{\sqrt{2}} T^0_{12}$ (each satisfying $\mathrm{tr}(T^2) = \frac{1}{2}$), exact tree-level gauge matching gives
$$
\alpha_{SU(2)}^{-1}(M_3) = \alpha_3^{-1}(M_3), \qquad
\alpha_{U(1)_{12}}^{-1}(M_3) = \frac{2}{3}\alpha_0^{-1}(M_3) + \frac{1}{3}\alpha_3^{-1}(M_3), \qquad
\alpha_{U(1)_1}^{-1}(M_2) = \frac{1}{2}\alpha_{SU(2)}^{-1}(M_2) + \frac{1}{2}\alpha_{U(1)_{12}}^{-1}(M_2).
$$
Evaluating the exact 9-boson 1-loop mass-matrix diagram $\delta\mathcal{M}_\ell = -\frac{3}{16\pi^2}\sum_{n=1}^9 (C^n \mathcal{M}_{\text{tree}} C^{n*})\ln(\mu^2/M_n^2)$ via numerical diagonalization of the exact $9\times 9$ mass-squared matrix $(M_F^2)_{\alpha\beta} = g_\alpha g_\beta \mathrm{tr}(\Phi_d^\dagger \{T^\alpha, T^\beta\}\Phi_d)$ confirms the sequential EFT matching formulas to $10^{-14}$ at $g_0 = g_3$ and bounds the finite $\mathcal{O}((g_0-g_3)^2)$ threshold remainder to $\le 0.30\%$ across $g_0/g_3 \in [0.85, 1.15]$.

**Matter-Independent Splitting Theorem:** At every stage, every Weyl multiplet in the fundamental/antifundamental representation contributes $S = \sum Q^2 = \frac{1}{2}$ (hence $+1/3$ to $b$) identically to both the non-Abelian and Abelian 1-loop beta functions ($d\alpha^{-1}/d\ln\mu = -b/(2\pi)$), and every complex scalar fundamental contributes $+1/6$ identically to both. For $n_W$ Weyl triplets ($n_W = 3$ for SM leptons; $n_W = 15$ for SM quarks+leptons) and $n_s^{(k)}$ light complex scalar fundamentals at stage $k$:
$$
b_{SU(3)_F} = -11 + \frac{n_W^{\text{UV}}}{3} + \frac{n_s^{(3)}}{6}, \quad b_{U(1)_F} = \frac{n_W^{\text{UV}}}{3} + \frac{n_s^{(3)}}{6} \implies b_{U(1)_F} - b_{SU(3)_F} = +11,
$$
$$
b_{SU(2)_{12}} = -\frac{22}{3} + \frac{n_W}{3} + \frac{n_s^{(2)}}{6}, \quad b_{U(1)_{12}} = \frac{n_W}{3} + \frac{n_s^{(2)}}{6} \implies b_{U(1)_{12}} - b_{SU(2)_{12}} = +\frac{22}{3},
$$
and $b_{U(1)_1} = \frac{n_W}{3} + \frac{n_s^{(1)}}{6}$. Consequently, running from a unified boundary $\alpha_3(\Lambda) = \alpha_0(\Lambda) = \alpha_F(\Lambda)$ down to $M_3$ produces an irreducible, matter-independent splitting $\alpha_0^{-1}(M_3) - \alpha_3^{-1}(M_3) = \frac{11}{2\pi}\ln(\Lambda/M_3) = 4.960$ at Sumino's $\Lambda = 17 M_3$ (`0812.2103` Eq. (7.1)), giving $\alpha_3(M_3)/\alpha_0(M_3) \simeq 1.155$ regardless of matter content.

Integrating the sequential 1-loop EFT couplings across $[M_1, M_2]$ and $[M_2, M_3]$ gives
$$
\Delta\ln Q_F = w_\tau\left(-\frac{3\,\bar\alpha_{32}}{8\pi}\ln\frac{M_\tau}{M_\mu}\right) + (-w_e)\left(-\frac{3\,\bar\alpha_{21}}{8\pi}\ln\frac{M_\mu}{M_e}\right),
$$
with $\bar\alpha_{32} = \frac{1}{2}(\langle\alpha_{SU(2)}\rangle + \langle\alpha_{U(1)_{12}}\rangle)$ on $[M_2, M_3]$ and $\bar\alpha_{21} = \langle\alpha_{U(1)_1}\rangle$ on $[M_1, M_2]$. Imposing Sumino's $SU(2)_L \times U(3)_F$ unification condition $\alpha_F(\Lambda) = \alpha_2^{\text{SM}}(\Lambda)$ and solving $\Delta\ln Q_{\text{QED+HVP}} + \Delta\ln Q_{\text{SM}}(\Lambda) + \Delta\ln Q_F = -\Delta_{\text{rel}}Q^{\text{pole}}$ (with $\pm 2\sigma$ PDG 2024 bands) yields:

| Sumino $SU(2)_L \times U(3)_F$ scenario | $\Lambda$ [TeV] | $M_3$ [TeV] | $M_{12}$ [TeV] | $M_1$ [TeV] ($2\sigma$ PDG 2024) | $\alpha_3/\alpha_0(M_3)$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Q+L ($n_W=15$, $\Lambda=M_3$, $n_s=3/2/1$) | $293.2$ | $293.2$ | $50.7$ | $4.97$ ($2.74\text{--}9.10$) | $1.000$ |
| Q+L ($n_W=15$, $\Lambda=M_3$, $n_s=0/0/0$) | $322.3$ | $322.3$ | $55.7$ | $5.46$ ($3.02\text{--}10.00$) | $1.000$ |
| Q+L ($n_W=15$, $\Lambda=5 M_3$, $n_s=3/2/1$) | $821.4$ | $164.3$ | $28.4$ | $2.79$ ($1.54\text{--}5.09$) | $1.086$ |
| Q+L ($n_W=15$, $\Lambda=17 M_3$, $n_s=3/2/1$) | $1908.4$ | $112.3$ | $19.4$ | $1.90$ ($1.05\text{--}3.47$) | $1.155$ |
| Q+L ($n_W=15$, $\Lambda=17 M_3$, $n_s=0/0/0$) | $3298.7$ | $194.0$ | $33.5$ | $3.29$ ($1.82\text{--}6.00$) | $1.154$ |
| Q+L + mirror anom. ($n_W^{\text{UV}}=30$, $\Lambda=17M_3$) | $20.3$ | $1.2$ | $0.2$ | $0.02$ ($0.01\text{--}0.04$) | $1.155$ |
| Leptophilic ($n_W=3$, $\Lambda=M_3$, $n_s=3/2/1$) | $1034.3$ | $1034.3$ | $178.8$ | $17.54$ ($9.69\text{--}32.07$) | $1.000$ |
| Leptophilic ($n_W=3$, $\Lambda=17 M_3$, $n_s=3/2/1$) | $2.495\times 10^5$ | $1.468\times 10^4$ | $2537.1$ | $248.92$ ($138.15\text{--}453.09$) | $1.152$ |

In the quark+lepton model (`1007.4739`), the lightest boson $A_1^1$ couples to $u, d, e, \nu_e$ with $g_L = -g_R = g_F/\sqrt{2} = \sqrt{2} e$ and $\mathrm{BR}(A_1^1\to e^+e^-) = 2/15$, giving a partonic Drell–Yan production rate $(g_{qL}^2+g_{qR}^2)\mathrm{BR}(e^+e^-)$ that is **$21.61\times$ larger (from $u\bar u$) and $16.76\times$ larger (from $d\bar d$)** than a Sequential SM $Z'_{\text{SSM}}$. Against ATLAS Run 2 $139\text{ fb}^{-1}$ dielectron searches (`arXiv:1903.06248`, excluding $Z'_\psi$ to $4.5\text{ TeV}$ and $Z'_{\text{SSM}}$ to $\sim 5.1\text{ TeV}$ with fiducial limits to $6\text{ TeV}$) and $K^+\to\pi^+e^-\mu^+$ ($M_{12} > 52\text{ TeV}, M_{11} > 5.1\text{ TeV}$ for diagonal/small-mixing down quarks, `1007.4739` Table 1), the $\Lambda = 17 M_3$ quark+lepton unification scenario is ruled out across its entire $2\sigma$ band (and collapses by $>2$ orders of magnitude when mandatory anomaly-cancelling fermions run on $[M_3, 17M_3]$; adding their $SU(2)_L$ charges above $M_3$ only worsens the tension by slowing $\alpha_2$).

---

### 4. One-Loop Coleman–Weinberg Gauge-Potential Obstruction and Strictly $\mu$-Independent Bound

In Landau gauge, the 1-loop $U(3)_F$ gauge Coleman–Weinberg effective potential for $\Phi = \mathrm{diag}(v_1, v_2, v_3)$ (with exact 9-boson mass-squared spectrum $M_{ij}^2 = \frac{1}{2}g_F^2(v_i^2 + v_j^2)$ for all $i,j \in \{1,2,3\}$, verified against $9\times 9$ trace diagonalization to $10^{-15}$) is
$$
V_{\text{CW}}^{\text{gauge}}(v; \mu) = \frac{3\,g_F^4}{256\pi^2} \sum_{i,j=1}^3 (v_i^2 + v_j^2)^2 \left[\ln\frac{g_F^2(v_i^2 + v_j^2)}{2\mu^2} - \frac{5}{6}\right],
$$
with $g_F^2 = 16\pi\bar\alpha_{\text{eff}}^{\text{QED}}$ ($\frac{3 g_F^4}{64\pi^2} = \frac{3}{4}\alpha_F^2 = 6.54\times 10^{-4}$). Defining $f(v) \equiv \sum_i v_i^2 - \frac{2}{3}(\sum_i v_i)^2$, Sumino's `0812.2103` Koide-enforcing potential $V_{K1} = \varepsilon_{K1}|\Phi^\alpha X_0^{\alpha\beta}\Phi^\beta|^2$ evaluates on diagonal real $\Phi$ to $V_{K1} = 4\varepsilon_{K1} f(v)^2$ (compared to Koide's $V_K = \lambda_K f(v)^2$, i.e., $\lambda_K = 4\varepsilon_{K1}$).

**Proof of the Irreducible $\mu$-Independent Bound:**
1. On diagonal real $\Phi = \mathrm{diag}(v_1,v_2,v_3)$, every renormalizable ($\dim \le 4$) $U(3)_F \times O(3)$-invariant polynomial operator—namely $\mathrm{tr}(\Phi^\dagger\Phi) = \sum v_i^2$, $[\mathrm{tr}(\Phi^\dagger\Phi)]^2 = (\sum v_i^2)^2$, $\mathrm{tr}((\Phi^\dagger\Phi)^2) = \sum v_i^4$ ($V_{\Phi 2}$), and $\mathrm{tr}(\Phi^T\Phi\Phi^\dagger\Phi^*) = \sum v_i^4$ ($V_{\Phi 3}$)—has a gradient lying strictly inside the 2D subspace $\mathrm{span}\{v, v^3\} \subset \mathbb{R}^3$.
2. Varying the renormalization scale $\mu \to \mu'$ shifts $\partial_k V_{\text{CW}}^{\text{gauge}}$ by $\propto v_k\sum_{i,j}(\delta_{ik}+\delta_{jk})(v_i^2+v_j^2) = 6 v_k^3 + 2(\sum v_j^2) v_k$, which also lies strictly inside $\mathrm{span}\{v, v^3\}$.
3. Let $v_K$ be the unit-norm ($\sum v_{K,i}^2 = 1$) exact Koide vacuum ($f(v_K) = 0$) and let $u_\perp \equiv (v_K \times v_K^3)/\|v_K \times v_K^3\|$. By construction, $u_\perp \cdot v_K = u_\perp \cdot v_K^3 = 0$, so $u_\perp \cdot \nabla V_{\text{poly}}(v_K) = 0$ identically for **arbitrary** tuning of $(m^2, \lambda, \varepsilon_{\Phi 2}, \varepsilon_{\Phi 3})$, and $u_\perp \cdot \nabla V_{\text{CW}}^{\text{gauge}}(v_K; \mu) = +6.1195900\times 10^{-6}$ is mathematically independent of $\mu$ (verified invariant to $4.7\times 10^{-20}$ across $\mu/g_F \in [0.01, 100]$).
4. Dotting the stationarity condition $\nabla(V_{K1} + V_{\text{poly}} + V_{\text{CW}}^{\text{gauge}}) = 0$ with $u_\perp$ gives $8\varepsilon_{K1} f(v) (u_\perp \cdot \nabla f) = -u_\perp \cdot \nabla V_{\text{CW}}^{\text{gauge}}$. Since $Q = \frac{2}{3} + f/(\sum v)^2 = \frac{2}{3}(1 + f)$ at $\sum v^2 = 1$, this yields the exact linear-response irreducible shift
   $$
   \left(\frac{\delta Q}{Q}\right)_{\text{CW}}^{\text{irred}} = -\frac{u_\perp \cdot \nabla V_{\text{CW}}^{\text{gauge}}}{8\varepsilon_{K1}\,(u_\perp \cdot \nabla f)} = +\frac{5.066201\times 10^{-7}}{\varepsilon_{K1}} \quad\left(+\frac{2.026481\times 10^{-6}}{\lambda_K}\text{ in } V_K\right).
   $$
   Full 3D nonlinear root-finding of $\nabla V_{\text{tot}} = 0$ (with positive-definite Hessian verified) at both $\mu = g_F v_0$ and $\mu = 17 M_3$ matches this analytic formula to $0.02\%$ at $\varepsilon_{K1} = 0.1$ ($+5.0652\times 10^{-6}$ at both scales) and $0.002\%$ at $\varepsilon_{K1} = 1.0$ ($+5.0661\times 10^{-7}$ at both scales).
5. Conversely, if one follows Sumino (`0812.2103` Sec. 6) and sets $\varepsilon_{\Phi 2}(\Lambda) = 0$ at $\mu = \Lambda = 17 M_3$ without fine-tuning, decomposing $-\nabla V_{\text{CW}}^{\text{gauge}}(v_K; 17M_3)$ in the basis $\{2v_K, 4v_K^3, \nabla f\}$ shows that $V_{\text{CW}}^{\text{gauge}}$ induces $\varepsilon_{\Phi 2}^{\text{eff}} = -5.9318\times 10^{-3}$, producing a direct shift $+1.9964\times 10^{-4}/\varepsilon_{K1}$ ($+26.2\sigma/\varepsilon_{K1}$) in $V_{K1}$ ($+7.9857\times 10^{-4}/\lambda_K = +104.8\sigma/\lambda_K$ in $V_K$) and violating Sumino's spectrum hierarchy $|\varepsilon_{\Phi 2}/\varepsilon_{\Phi 3}| \approx 6\times 10^{-3}$, $\varepsilon_{\Phi 3}/\varepsilon_{K1} \lesssim 10^{-3}$ unless $\varepsilon_{K1} \gg 4\pi$.

---

### 5. Quantitative Obstructions in SUSY Inverted-Hierarchy Models (`1203.2028`, `1805.09533`, `1809.00425`)

#### 5.1 Generator Normalization and Sequential SUSY EFT Running

In `1203.2028` Eqs. (3.15), (4.1), and (4.4), the gauge boson masses $M_{ij}^2 = g_F^2 v_\Psi^2(z_i^{-2} + z_j^{-2})$ ($M_{ii}^2 = 2 g_F^2 v_\Psi^2 z_i^{-2}$) and four-fermion coefficient $G_{ij}/\sqrt{2} = g_F^2/(2 M_{ij}^2)$ correspond to standard generator normalization $\mathrm{tr}(T^a T^b) = \frac{1}{2}\delta^{ab}$ ($\sum_a (T^a)_{ij}(T^a)_{ji} = \frac{1}{2}$). In this normalization, the 1-loop SUSY chiral superfield anomalous dimension $\gamma_\Phi^{(1)} = -\frac{2 g_F^2}{16\pi^2} C_2$ summed over $\ell \sim {\bf 3}$ and $e^c \sim \bar{\bf 3}$ gives $\mu\frac{d\ln y_i}{d\mu} = -\frac{\alpha_F^{\text{std}}}{2\pi}\sum_{j=1}^3 1$, hence integrating from $M_{ij}$ to $\mu$ yields $\delta\ln y_i = +\frac{\alpha_F^{\text{std}}}{4\pi}\sum_j \ln(M_{ij}^2/\mu^2)$. Matching to $\rho\zeta = \frac{3\alpha_{\text{em}}}{4\pi}\zeta$ gives $\zeta = \frac{1}{3}\frac{\alpha_F^{\text{std}}}{\alpha_{\text{em}}}$, so the physical coupling at $\zeta = 7/4$ is $\alpha_F^{\text{std}} = 3\zeta\alpha_{\text{eff}} = 0.03876$ ($g_F = 0.6979$)—twice the $\alpha_F$ appearing in `1203.2028` Eq. (2.3) (which implicitly rescaled $\mathrm{tr}(T^a T^b) = 1$, or dropped the $\frac{1}{2}$ in $\ln(\mu/M_{ij}) = -\frac{1}{2}\ln(M_{ij}^2/\mu^2)$).

Under the inverted sequential breaking $SU(3)_F\times U(1)_F \xrightarrow{M_{11}} SU(2)_{23}\times U(1)_{23} \xrightarrow{M_{22}} U(1)_3 \xrightarrow{M_{33}} \emptyset$ ($M_{11}:M_{22}:M_{33} = 58.97:14.38:1$), SUSY 1-loop beta functions $b = -3C_2(G) + \sum_{\text{chiral}} S(R)$ obey the matter-independent splittings $b_{U(1)_F} - b_{SU(3)_F} = +9$ and $b_{U(1)_{23}} - b_{SU(2)_{23}} = +6$ for fundamental chiral matter. Even with $\Lambda = M_{11}$ (zero UV running above $M_{11}$), running $\alpha_{SU(2)_{23}}$ and $\alpha_{U(1)_{23}}$ across $[M_{22}, M_{11}]$ (weighted $\frac{3}{4}\alpha_{SU(2)} + \frac{1}{4}\alpha_{U(1)_{23}}$) and $\alpha_{U(1)_3}$ across $[M_{33}, M_{22}]$ shifts $\Delta\ln Q$ relative to constant $\alpha_F$ ($\zeta = 7/4$) by $+2.064\times 10^{-5}$ ($+2.7\sigma$, minimal leptons + minimal $\Psi,\bar\Psi$: $b = (-2.5, +3.5, +2.5)$), $+1.811\times 10^{-4}$ ($+23.8\sigma$, quarks+leptons as in `1203.2028` Sec. 4: $b = (+3.5, +9.5, +8.5)$), and $+3.010\times 10^{-4}$ ($+39.5\sigma$, full Table 1 light fields: $b = (+9.5, +15.5, +11.5)$).

#### 5.2 Universal Two-Loop MSSM $\tan\beta$ Bound

Integrating the 2-loop MSSM RGEs (Martin–Vaughn 1994) from `AHS25` Table 4 $\overline{\text{DR}}$ inputs at $M_{\text{SUSY}} = 3\text{ TeV}$ up to $\Lambda$ (matching `AHS25` Table 5 at $M_{\text{GUT}} = 2\times 10^{16}\text{ GeV}$ to $1.56\%$ at $\tan\beta=10$ and $0.4\%$ at $\tan\beta = 30, 50$) shows that $\beta_{y_\tau}^{\text{MSSM}} - \beta_{y_\mu}^{\text{MSSM}} \simeq \frac{3 y_\tau^2}{16\pi^2} \propto 1 + \tan^2\beta$ drives $Q(\Lambda)$ monotonically **upward**—the **same** sign as QED:

| Family scale $\Lambda$ [GeV] | $\tan\beta_{\max}(2\sigma)$ | $\Delta\ln Q_{\text{MSSM}}$ ($\tan\beta = 5$) | $\Delta\ln Q_{\text{MSSM}}$ ($\tan\beta = 10$) | $\Delta\ln Q_{\text{MSSM}}$ ($\tan\beta = 30$) |
| :---: | :---: | :---: | :---: | :---: |
| $10^5$ | $3.78$ | $+2.597\times 10^{-5}$ ($+3.4\sigma$) | $+1.010\times 10^{-4}$ ($+13.2\sigma$) | $+9.115\times 10^{-4}$ ($+119.6\sigma$) |
| $10^6$ | $2.90$ | $+4.204\times 10^{-5}$ ($+5.5\sigma$) | $+1.636\times 10^{-4}$ ($+21.5\sigma$) | $+1.491\times 10^{-3}$ ($+195.6\sigma$) |
| $10^8$ | $2.13$ | $+7.192\times 10^{-5}$ ($+9.4\sigma$) | $+2.803\times 10^{-4}$ ($+36.8\sigma$) | $+2.598\times 10^{-3}$ ($+340.9\sigma$) |
| $10^{10}$ | $1.74$ | $+9.891\times 10^{-5}$ ($+13.0\sigma$) | $+3.861\times 10^{-4}$ ($+50.7\sigma$) | $+3.632\times 10^{-3}$ ($+476.5\sigma$) |
| $10^{12}$ | $1.49$ | $+1.232\times 10^{-4}$ ($+16.2\sigma$) | $+4.812\times 10^{-4}$ ($+63.1\sigma$) | $+4.587\times 10^{-3}$ ($+601.8\sigma$) |
| $2\times 10^{16}$ | $1.18$ | $+1.666\times 10^{-4}$ ($+21.9\sigma$) | $+6.522\times 10^{-4}$ ($+85.6\sigma$) | $+6.360\times 10^{-3}$ ($+834.5\sigma$) |

#### 5.3 Exact Incompatibility of $Q(\Lambda) = 2/3$ and $\kappa(\Lambda) = 1/486$ (`arXiv:1805.09533`)

In `1203.2028` Eqs. (2.6)–(2.7), the off-diagonal gauge bosons shift the high-scale mass ratios according to
$$
\ln\frac{m_i(\Lambda)}{m_3(\Lambda)} = \ln\frac{m_i^{\text{pole}}}{m_3^{\text{pole}}} + \Delta_{\text{QED+HVP}}\ln\frac{m_i}{m_3} + \rho_{\text{eff}}\,\zeta\, F_{i3},
$$
with $F_{13} = \frac{1}{2}\ln\frac{m_\tau^2}{m_e^2} + \frac{1}{2}\ln\frac{m_\mu^2}{m_e^2} + \ln\frac{1+m_e/m_\mu}{1+m_\mu/m_\tau}$ and $F_{23} = \frac{1}{2}\ln\frac{m_\tau^2}{m_\mu^2} + \ln\frac{1+m_e/m_\mu}{1+m_e/m_\tau}$. Solving $Q(\Lambda) = 2/3$ with our exact dispersive QED+HVP ratios gives $\zeta_*^{(Q)} = 1.74773$, at which $m_e(\Lambda)/m_\tau(\Lambda)$ is shifted upward by $+1.286\%$. Because $\kappa \propto \sqrt{m_e}$ is linearly sensitive to $\sqrt{m_e}$ (whereas $Q$ has $|w_e| = 0.0132$), this drives $\kappa(\Lambda) = 0.00207537$ ($+0.8631\%, +247.1\sigma$ above $1/486$)—$3.16\times$ worse than $\kappa^{\text{pole}} = 0.00206323$ ($+0.2731\%, +78.2\sigma$). Conversely, solving $\kappa(\Lambda) = 1/486$ requires $\zeta_*^{(\kappa)} = 1.05502$, which breaks $Q(\Lambda) = 2/3$ by $+6.905\times 10^{-4}$ ($+90.6\sigma$). Note that including MSSM $\tan\beta$ running forces $\zeta_*^{(Q)}$ even higher, exacerbating the $\kappa$ tension further. Finally, Belle II 2024 (`arXiv:2405.14625`) measures $|g_\mu/g_e|_\tau = 0.9974 \pm 0.0019$ ($-1.37\sigma$ below 1); constraining Koide–Yamashita's strictly positive prediction $\Delta R_\tau = \epsilon_\mu = \frac{1}{4}z_2^2(v_W/v_\Psi)^2 > 0$ via a physical-boundary 95% CL upper limit gives $\epsilon_\mu < 2.395\times 10^{-3}$, i.e., $v_\Psi > 0.60\text{ TeV}$ ($M_{33} > 0.61\text{ TeV}$), while eliminating the $+1\sigma$ positive excess that motivated `1203.2028`.

## Verification

All analytical identities, numerical evaluations, linear-programming positivity bounds, differential-equation integrations, and nonlinear minimizations are independently verified by [`verify.py`](file:///workspace/submission/PC-000163/verify.py) (Python 3 with `numpy` and `scipy` only, zero network calls, `warnings.simplefilter("error")`, runtime `2.95 s`, exit code `0`). Specifically, `verify.py` certifies:

1. **Module 1 (PDG 2024 Baseline):** Reproduces $Q^{\text{pole}} = 0.6666644634 \pm 0.0000050810$ ($-0.43\sigma$), $m_\tau^{\text{Koide}} = 1776.96903\text{ MeV}$, $w_i$, the $14.20\% / 85.80\%$ two-interval decomposition, and $\kappa^{\text{pole}} = 0.0020632328$ ($+78.2\sigma$).
2. **Module 2 (Dispersive HVP, Positivity LP & SM RGE):**
   - Verifies 64-point Gauss–Legendre `K_raw` and `K_g2` against `scipy.integrate.quad` to $< 10^{-12}$ and strict positivity $K_{\text{mass}}(s; M_a, M_b) > 0$ on 200 grid points in $[10^{-8}, 10^6]\text{ GeV}^2$.
   - Verifies 2-loop leptonic dispersion integrals against exact Bekavac/Marquard/Martin analytical formulas to $< 10^{-11}$ (`-3.28e-12`, `-8.65e-12`, `+5.40e-12`).
   - Certifies the row-normalized positivity LP upper/lower bounds on a 5,000-point grid with zero violations and verified subset monotonicity ($[2m_\pi, 11.199] \subset [m_{\pi^0}, 11.199]$), computes the pQCD tail and BMW lattice stress test ($+0.010\sigma$), compares against Arason (`Bias 1 = +19.53 sigma`), `AHS25` (`Bias 2a = +0.50 sigma`), and `HZ20` (`Bias 2b = +0.28 sigma`), and integrates 2-loop SM RGEs to $M_{\text{Pl}}$ (confirming $K^{-1}(d,s,b) = 2/3$ crossing at $263.80\text{ TeV}$).
3. **Module 3 (Sumino Sequential EFT & Unification):** Verifies $\mathrm{tr}(T^a T^b) = \frac{1}{2}\delta^{ab}$, exact $9\times 9$ mass-matrix diagonalization vs. sequential EFT matching ($10^{-14}$ at $g_0 = g_3$; $\le 0.30\%$ for $g_0/g_3 \in [0.85, 1.15]$), matter-independent beta splittings $+11$ and $+22/3$, exact central and $\pm 2\sigma$ unification scales across 8 matter/cutoff scenarios, and the $21.61\times$ ($u\bar u$) / $16.76\times$ ($d\bar d$) partonic $\sigma\cdot\mathrm{BR}$ ratio of $A_1^1$ vs. $Z'_{\text{SSM}}$.
4. **Module 4 (Coleman–Weinberg Obstruction):** Verifies the 9-boson mass spectrum to $10^{-15}$, analytic gradient vs. finite differences to $10^{-11}$, exact $\mu$-invariance of $u_\perp \cdot \nabla V_{\text{CW}}^{\text{gauge}}$ to $4.7\times 10^{-20}$, the $\varepsilon_{\Phi 2}(\Lambda) = 0$ induced quartic ($-5.932\times 10^{-3}$), and full 3D nonlinear stationary-point solutions with positive-definite Hessians matching the exact linear-response formula to $< 0.02\%$ across $\varepsilon_{K1} \in \{0.1, 1.0, 5.0\}$ and both $\mu = g_F v_0$ and $\mu = 17 M_3$.
5. **Module 5 (Koide–Yamashita SUSY Obstructions):** Verifies sequential SUSY EFT shifts ($+2.7\sigma$ to $+39.5\sigma$), 2-loop MSSM RGE cross-checks against `AHS25` Table 5 ($0.39\text{--}1.56\%$), $\tan\beta_{\max}(\Lambda)$ from $10^5\text{ GeV}$ to $2\times 10^{16}\text{ GeV}$, the exact $Q$–$\kappa$ incompatibility ($+247.1\sigma$ at $\zeta_*^{(Q)}$; $+90.6\sigma$ at $\zeta_*^{(\kappa)}$), and the Belle II 2024 95% CL bound $v_\Psi > 0.60\text{ TeV}$.

### Explicit Approximations & Uncertainties
- **QED/HVP sector:** 3-loop RG resummation on $[M_\mu, M_\tau]$ uses an approximate smooth hadronic $\Delta\alpha_{\text{had}}(q^2)$ strictly inside the sub-leading $\mathcal{O}(\alpha^3)$ VP-chain term ($+2.19\times 10^{-6}$ in $\ln(m_\tau/m_\mu)$); varying this profile by $\pm 20\%$ shifts $\ln Q$ by $< 10^{-7}$. Residual 4-loop QED and 1-loop EW flavor-breaking terms are $\lesssim 2\times 10^{-7}$ ($< 0.03\sigma$).
- **Sumino & Koide–Yamashita gauge sectors:** Sequential EFT running is evaluated at 1-loop with step-function matching at $M_k$; exact 9-boson diagonalization confirms 1-loop finite threshold remainders are $\le 0.3\%$ at $\alpha_3/\alpha_0 = 1.155$, well below the $\pm 2\sigma$ PDG 2024 unification band.
- **MSSM running:** Evaluated at 2-loop in $\overline{\text{DR}}$ from a single degenerate threshold $M_{\text{SUSY}} = 3\text{ TeV}$ with zero $\tan\beta$-enhanced SUSY threshold corrections ($\eta_\ell = \eta_\tau = 0$); non-universal slepton/trilinear thresholds $\eta_\tau \neq \eta_\ell$ would constitute an independent tuning parameter.

## Sources

All sources listed below were directly downloaded and inspected:

1. Y. Sumino, *Family Gauge Symmetry and Koide's Mass Formula*, Phys. Lett. B 671 (2009) 477, `arXiv:0812.2090`, <https://arxiv.org/abs/0812.2090>
2. Y. Sumino, *Family Gauge Symmetry as an Origin of Koide's Mass Formula and Charged Lepton Spectrum*, JHEP 05 (2009) 075, `arXiv:0812.2103`, <https://arxiv.org/abs/0812.2103>
3. Y. Koide, *What Physics Does The Charged Lepton Mass Relation Tell Us?*, FLASY 2018, `arXiv:1809.00425`, <https://arxiv.org/abs/1809.00425>
4. A. Rivero, *New sum rules of the Koide type*, Phys. Lett. B (2026), `arXiv:2606.10060`, <https://arxiv.org/abs/2606.10060>
5. Y. Koide, Y. Sumino, and M. Yamanaka, *Tests of a Family Gauge Symmetry Model at $10^3$ TeV Scale*, Phys. Lett. B 695 (2011) 279, `arXiv:1007.4739`, <https://arxiv.org/abs/1007.4739>
6. Y. Koide and T. Yamashita, *Family Gauge Bosons with an Inverted Mass Hierarchy*, Phys. Lett. B 711 (2012) 384, `arXiv:1203.2028`, <https://arxiv.org/abs/1203.2028>
7. Y. Koide and T. Yamashita, *Charged Lepton Mass Relations in a SUSY Scenario*, Phys. Lett. B 787 (2018) 171, `arXiv:1805.09533`, <https://arxiv.org/abs/1805.09533>
8. Y. Koide, *Sumino Model and My Personal View*, `arXiv:1701.01921`, <https://arxiv.org/abs/1701.01921>
9. A. Strumia, *Naturalness of Koide's relation*, `arXiv:2610.10696`, <https://arxiv.org/abs/2610.10696>
10. N. Li and B.-Q. Ma, *Energy scale independence of Koide's relation for quark and lepton masses*, Phys. Rev. D 73 (2006) 013009, `hep-ph/0601031`, <https://arxiv.org/abs/hep-ph/0601031>
11. Z.-z. Xing and H. Zhang, *On the Koide-like Relations for the Running Masses of Charged Leptons, Neutrinos and Quarks*, Phys. Lett. B 635 (2006) 107, `hep-ph/0602134`, <https://arxiv.org/abs/hep-ph/0602134>
12. S. Antusch, K. Hinze, and S. Saad, *Updated Running Quark and Lepton Parameters at Various Scales*, `arXiv:2510.01312`, <https://arxiv.org/abs/2510.01312>
13. G.-y. Huang and S. Zhou, *Precise Values of Running Quark and Lepton Masses in the Standard Model*, Phys. Rev. D 103 (2021) 016010, `arXiv:2009.04851`, <https://arxiv.org/abs/2009.04851>
14. S. P. Martin and D. G. Robertson, *Standard Model parameters in the tadpole-free pure $\overline{\text{MS}}$ scheme (SMDR)*, Phys. Rev. D 100 (2019) 073004, `arXiv:1907.02500`, <https://arxiv.org/abs/1907.02500>
15. S. P. Martin, *Matching relations for decoupling in the Standard Model at two loops and beyond*, Phys. Rev. D 99 (2019) 033007, `arXiv:1812.04100`, <https://arxiv.org/abs/1812.04100>
16. S. Bekavac, A. Grozin, D. Seidel, and M. Steinhauser, *Light quark mass effects in the on-shell renormalization constants*, JHEP 10 (2007) 006, `arXiv:0708.1729`, <https://arxiv.org/abs/0708.1729>
17. P. Marquard, A. V. Smirnov, V. A. Smirnov, M. Steinhauser, and D. Wellmann, *$\overline{\text{MS}}$-on-shell quark mass relation up to four loops in QCD and a general $SU(N)$ gauge group*, Phys. Rev. D 94 (2016) 074025, `arXiv:1606.06754`, <https://arxiv.org/abs/1606.06754>
18. A. L. Kataev and V. S. Molokoedov, *Multiloop contributions to the on-shell-$\overline{\text{MS}}$ heavy quark mass relation in QCD and the asymptotic structure of the corresponding series: the updated consideration*, Eur. Phys. J. C 80 (2020) 1160, `arXiv:1807.05406`, <https://arxiv.org/abs/1807.05406>
19. A. Keshavarzi, D. Nomura, and T. Teubner, *$g-2$ of charged leptons, $\alpha(M_Z^2)$ and the hyperfine splitting of muonium*, Phys. Rev. D 101 (2020) 014029, `arXiv:1911.00367`, <https://arxiv.org/abs/1911.00367>
20. ATLAS Collaboration, *Search for high-mass dilepton resonances using 139 fb$^{-1}$ of $pp$ collision data collected at $\sqrt{s}=13$ TeV with the ATLAS detector*, Phys. Lett. B 796 (2019) 68, `arXiv:1903.06248`, <https://arxiv.org/abs/1903.06248>
21. Belle II Collaboration, *Test of light-lepton universality in $\tau$ decays with the Belle II experiment*, JHEP 08 (2024) 205, `arXiv:2405.14625`, <https://arxiv.org/abs/2405.14625>
22. Wikipedia, *Koide formula* (accessed 2026-12-27), <https://en.wikipedia.org/wiki/Koide_formula>

## Comparison with known results

- **Earlier Physics Commons submissions:** None (verified via GitHub issue search on `OpenRSI-Foundation/physics-commons` for `[PC-163]` / `[PC-000163]`).
- **Versus Li & Ma (`hep-ph/0601031`), Xing & Zhang (`hep-ph/0602134`), Sumino (`0812.2090`, `0812.2103`), Koide–Sumino–Yamanaka (`1007.4739`), Koide–Yamashita (`1203.2028`, `1805.09533`), Koide (`1809.00425`), and Strumia (`2610.10696`):** Every one of these studies evaluated $Q_{\overline{\text{MS}}}(M_Z)$ using the fixed-$\alpha(M_Z)$ linear 1-loop Arason formula, obtaining $(Q(M_Z) - Q^{\text{pole}})/Q^{\text{pole}} \approx +1.89\times 10^{-3}$. Our UV-finite dispersive HVP + 3-loop QED calculation lowers this to $+1.74283\times 10^{-3}$, removing a $+1.488\times 10^{-4}$ ($+19.53\sigma$) systematic bias and establishing the exact effective coupling $(\bar\alpha_{\text{eff}}^{\text{QED}})^{-1} = 135.450$ ($\bar\alpha_{e\mu}^{-1} = 136.584$, $\bar\alpha_{\mu\tau}^{-1} = 135.264$) that any radiative-cancellation mechanism must actually match.
- **Versus `SMDR` (`1907.02500`), Huang & Zhou (`2009.04851`), Antusch, Hinze & Saad (`2510.01312`), and Rivero (`2606.10060`):** `SMDR`-based evaluations stop RG evolution at $Q = m_c$ and treat $u,d,s$ as massless perturbative quarks below $m_c$, introducing a $+3.84\times 10^{-6}$ ($+0.50\sigma$) upward bias in `AHS25` Eq. (2.4) ($+2.15\times 10^{-6} = +0.28\sigma$ in `HZ20` Table 3) plus a $0.09\%$ low-scale truncation error on $m_e(M_Z)$. Our certified positivity-sandwich dispersive evaluation reduces the total theoretical uncertainty on $(Q_{\overline{\text{MS}}}(M_Z) - Q^{\text{pole}})/Q^{\text{pole}}$ to $\lesssim 2\times 10^{-7}$—more than an order of magnitude tighter than `SMDR`/`HZ20` and $30\times$ below PDG 2024 experimental uncertainty.
- **Versus Sumino (`0812.2090`, `0812.2103`) and Koide–Sumino–Yamanaka (`1007.4739`):** Sumino explicitly left open the running of $\alpha_F$ across $U(3)_F \to U(2)_{12} \to U(1)_1$ (`0812.2103` Sec. 2) and argued qualitatively that setting $\varepsilon_{\Phi 2}(\Lambda) = 0$ at $\mu = \Lambda \approx 17 M_3$ avoids fine-tuning (`0812.2103` Sec. 6). We resolve both questions quantitatively: (i) the matter-independent gauge-splitting theorem ($+11$, $+22/3$) and sequential EFT running push quark+lepton $SU(2)_L \times U(3)_F$ unification at $\Lambda = 17 M_3$ down to $M_{11} = 1.90\text{ TeV}$ ($0.02\text{ TeV}$ with anomaly-cancelling fermions at $M_3$), below ATLAS Run 2 $e^+e^-$ and $K^+\to\pi^+e^-\mu^+$ limits; and (ii) the 1-loop gauge Coleman–Weinberg potential induces $\varepsilon_{\Phi 2}^{\text{eff}} = -5.93\times 10^{-3}$ at $\mu = 17M_3$ (invalidating the $\varepsilon_{\Phi 2}(\Lambda)=0$ escape) and leaves a strictly $\mu$-independent, counterterm-independent irreducible shift $\delta Q_{\text{CW}}^{\text{irred}}/Q = +5.066\times 10^{-7}/\varepsilon_{K1}$ even under arbitrary polynomial counterterm fine-tuning.
- **Versus Koide–Yamashita (`1203.2028`, `1805.09533`) and Koide (`1809.00425`):** Neither paper computed the sequential SUSY $U(3)_F$ gauge running (which breaks $\zeta = 7/4$ by $+2.7\sigma$ to $+39.5\sigma$ even at $\Lambda = M_{11}$), the constructive 2-loop MSSM $\tan\beta$ running bound ($\tan\beta \le 3.78$ at $10^5\text{ GeV}$ down to $1.18$ at $M_{\text{GUT}}$), nor the effect of the uncompensated $+1.286\%$ electron shift on $\kappa = 1/486$ (`1805.09533`), which we prove worsens $\kappa(\Lambda)$ from $+78.2\sigma$ to $+247.1\sigma$ ($3.16\times$ worse), rendering simultaneous dynamical preservation of $Q = 2/3$ and $\kappa = 1/486$ quantitatively inconsistent.
- **Versus Rivero (`2606.10060`):** We confirm Rivero's inverse down-quark crossing $K^{-1}(d,s,b) = 2/3$ near $264\text{ TeV}$ in 2-loop SM running and sharpen the contrast with $Q(e,\mu,\tau)$: whereas $K^{-1}(d,s,b)$ flows toward $2/3$ in the UV via $y_t^2$, $Q(e,\mu,\tau)$ departs monotonically from $2/3$ from $M_e$ all the way to $M_{\text{Pl}}$ ($+229.4\sigma$), placing stringent, independently testable constraints on every proposed UV radiative-cancellation mechanism.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-070 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
