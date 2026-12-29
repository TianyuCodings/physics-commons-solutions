# Radiative Corrections, Dispersive Positivity Bounds, and Dynamical Obstructions for High-Scale Origins of the Charged-Lepton Koide Relation

## Result

Building on and extending the earlier accepted Physics Commons submission [`#11212`](https://github.com/OpenRSI-Foundation/physics-commons/issues/11212) (which already established the PDG 2026 pole baseline, identified the fixed-$\alpha(M_Z)$ Arason linearization bias in Koide `arXiv:1809.00425` Eq. (1.1) and Xing–Zhang `hep-ph/0602134` Eq. (9), audited Sumino's $(3,\bar 3)$ LR cancellation and 9-channel anomalies, updated Rivero's $K^{-1}(d,s,b)$ crossing to PDG 2026, and proved Haar/simplex look-elsewhere and flavon-potential no-go theorems), we establish four quantitative results beyond `#11212` and the published literature governing the radiative link between a high-scale charged-lepton Koide relation $Q(\Lambda) = 2/3$ and the physical pole-mass ratio $Q^{\text{pole}} = (m_e + m_\mu + m_\tau)/(\sqrt{m_e} + \sqrt{m_\mu} + \sqrt{m_\tau})^2$:

1. **UV-Finite Two-Loop Dispersive Vacuum-Polarization Theorem, Certified Hadronic Positivity Bounds, and Resolution of the `Q_MSbar(M_Z)` Discrepancy vs. `#11212` and `SMDR`:**
   - With PDG 2024/2026 charged-lepton pole masses ($m_e = 0.51099895000(15)\text{ MeV}$, $m_\mu = 105.6583755(23)\text{ MeV}$, $m_\tau = 1776.93(9)\text{ MeV}$; updating $m_e$ to PDG 2026 $0.51099895069\text{ MeV}$ shifts $Q^{\text{pole}}$ by $-1.19\times 10^{-11}$), $Q^{\text{pole}} = 0.6666644634 \pm 0.0000050810$ ($-0.43\sigma$ from $2/3$, $m_\tau^{\text{Koide}} = 1776.96903\text{ MeV}$).
   - We prove an exact UV-finite, renormalization-scale-independent 2-loop dispersion integral for the fermionic/hadronic vacuum-polarization (VP) shift to any lepton mass ratio $\ln[\bar m_a(\mu)/\bar m_b(\mu)] - \ln(M_a/M_b)$ with a strictly positive kernel $K_{\text{mass}}(s; M_a, M_b) > 0$. Cross-checked against analytical 2-loop QED formulas (Bekavac et al. 2007, Marquard et al. 2016, Martin 2019) on all leptonic loops to $< 10^{-11}$, this kernel admits **model-independent optical-theorem positivity sandwich bounds** using $R_{\text{had}}(s) \ge 0$ and four KNT19 (`arXiv:1911.00367` Table 1) dispersion moments below $\sqrt{s} = 11.199\text{ GeV}$ ($a_e^{\text{had}}, a_\mu^{\text{had}}, a_\tau^{\text{had}}, \Delta\alpha_{\text{had}}^{(5)}(M_Z^2)$), certified with zero violations on a 5,000-point grid:
     $$
     \Delta_{\text{had}}^{(2)}\ln\frac{\bar m_\tau}{\bar m_\mu} = \left(2.3232 \pm 0.0438_{\text{pos}} \pm 0.0164_{\text{exp}}\right)\times 10^{-5}, \qquad
     \Delta_{\text{had}}^{(2)}\ln\frac{\bar m_\mu}{\bar m_e} = \left(8.594 \pm 0.085_{\text{pos}} \pm 0.068_{\text{exp}}\right)\times 10^{-7},
     $$
     yielding a strictly positive hadronic VP Koide shift $\Delta_{\text{had}}^{(2)}\ln Q = (+3.507 \pm 0.066_{\text{pos}} \pm 0.025_{\text{exp}})\times 10^{-6}$ ($+0.460\sigma$ of current PDG error; $\sim 3\text{--}5\sigma$ at future $\sigma(m_\tau) \sim 0.01\text{ MeV}$ facilities). Shifting low-energy $R_{\text{had}}(s)$ near $m_\rho$ by $\Delta a_\mu^{\text{had}} = +20\times 10^{-10}$ (the BMW/WP25 lattice vs. $e^+e^-$ tension) shifts $\Delta_{\text{had}}^{(2)}\ln Q$ by only $+7.67\times 10^{-8}$ ($+0.010\sigma$).
   - Combining 1- and 2-loop photonic QED, 2-loop leptonic and dispersive hadronic VP, unified 3-loop pure-lepton EFT resummation plus the $\mathcal{O}(\alpha^3)$ HVP-lepton VP-chain cross-term, flavor-universal electroweak matching at $M_Z$ (flavor breaking bounded by $\mathcal{O}(y_\tau^2/(16\pi^2)) = 6.25\times 10^{-7}$, $|\Delta_{\text{EW}}^{(1)}\ln Q| < 1.88\times 10^{-7}$), and 2-loop SM RGE running to $M_{\text{Pl}}$ gives
     $$
     Q_{\overline{\text{MS}}}(M_Z) = 0.66782634 \pm 0.00000014_{\text{th}}, \qquad \frac{Q_{\overline{\text{MS}}}(M_Z) - Q^{\text{pole}}}{Q^{\text{pole}}} = +1.74282\times 10^{-3} \quad (+228.7\sigma),
     $$
     rising by a further $+4.678\times 10^{-6}$ ($+0.61\sigma$) at $\mu = 10^{16}\text{ GeV}$ and $+5.580\times 10^{-6}$ ($+0.73\sigma$) at $M_{\text{Pl}} = 1.22\times 10^{19}\text{ GeV}$. The two-interval effective QED couplings are $\bar\alpha_{e\mu}^{-1} = 136.578$ (weight $14.20\%$) and $\bar\alpha_{\mu\tau}^{-1} = 135.266$ (weight $85.80\%$), giving a linear-weighted overall $(\bar\alpha_{\text{eff}}^{\text{QED}})^{-1} = 135.450$.
   - **Resolution of discrepancies across the literature and `#11212`:** Our dispersive value $0.66782634$ lies $+6.114\times 10^{-6}$ ($+1.203\sigma$, $\sim 44\times$ our theoretical uncertainty) **above** Physics Commons `#11212`'s $0.66782023$ and $-2.567\times 10^{-6}$ ($-0.51\sigma$) **below** `SMDR`/`AHS25` Eq. (2.4) ($0.66782891$). Direct code-level dissection of `#11212` accounts for $100\%$ of the $+6.114\times 10^{-6}$ gap: (i) $+2.091\times 10^{-6}$ from removing a spurious on-shell $-5/6$ constant placed inside $\overline{\text{MS}}$ $\alpha^{-1}(\mu)$ for $\mu < 1\text{ GeV}$, (ii) $+1.526\times 10^{-6}$ from removing `#11212`'s wrong-sign net hadronic artifact (which depressed $\bar m_\tau(m_\tau)$ via $-\Delta\alpha_{\text{had}}(m_\tau)/\pi$ without compensating 2-loop hadronic matching while resetting $\alpha(\mu)$ at $0.30, 0.50\text{ GeV}$), (iii) $+1.003\times 10^{-7}$ from 2-loop heavy-lepton decoupling, Bekavac finite-mass functions, and 3-loop pure-lepton resummation, and (iv) $+2.397\times 10^{-6}$ from the true positive dispersive HVP shift. Relative to `SMDR`/`AHS25` ($+3.85\times 10^{-6} = +0.51\sigma$ in $\Delta Q/Q$) and `HZ20` ($+2.16\times 10^{-6} = +0.28\sigma$, with $\pm 0.09\%$ low-scale truncation error on $m_e(M_Z)$), our dispersive method eliminates the perturbative massless-$u,d,s$ bias below $m_c$.

2. **Sequential-EFT Running, Matter-Independent Gauge-Splitting Theorem, and Direct-Search Obstruction in Sumino's Non-SUSY $U(3)_F$ Mechanism (`arXiv:0812.2090`, `0812.2103`, `1007.4739`):**
   - For any fundamental/antifundamental $U(3)_F$ matter content under sequential breaking $SU(3)_F\times U(1)_F \xrightarrow{M_3} SU(2)_{12}\times U(1)_{12} \xrightarrow{M_2} U(1)_1 \xrightarrow{M_1} \emptyset$ ($M_3:M_2:M_1 = 58.97:14.38:1$), pure Yang–Mills self-interactions enforce the exact **matter-independent splitting theorem** $b_{U(1)_F} - b_{SU(3)_F} = +11$ ($\mu > M_3$) and $b_{U(1)_{12}} - b_{SU(2)_{12}} = +22/3$ ($M_2 < \mu < M_3$), inducing an irreducible $\alpha_3(M_3)/\alpha_0(M_3) \simeq 1.155$ universality violation at Sumino's EFT cutoff $\Lambda = 17 M_3$.
   - Tree-level sequential EFT matching $\alpha_{U(1)_{12}}^{-1}(M_3) = \frac{2}{3}\alpha_0^{-1} + \frac{1}{3}\alpha_3^{-1}$ and $\alpha_{U(1)_1}^{-1}(M_2) = \frac{1}{2}\alpha_{SU(2)}^{-1} + \frac{1}{2}\alpha_{U(1)_{12}}^{-1}$ is verified against $9\times 9$ gauge-boson mass-matrix diagonalization (matching to $10^{-14}$ at $g_0 = g_3$ with finite threshold remainder $\le 0.30\%$ for $|g_0/g_3 - 1| \le 0.15$).
   - Embedding Sumino's $SU(2)_L \times U(3)_F$ unification ($\alpha_F(\Lambda) = \alpha_2^{\text{SM}}(\Lambda)$) into 2-loop SM running and dispersive QED+HVP shifts yields sharp predictions for the quark+lepton $U(3)_F$ model ($n_W = 15$ Weyl triplets). At Sumino's EFT hierarchy $\Lambda = 17 M_3$ with light flavon components ($n_s = (3,2,1)$), $M_{11} = 1.90\text{ TeV}$ ($2\sigma$ PDG window: $1.05\text{--}3.47\text{ TeV}$, $M_{12} = 19.4\text{ TeV}$); including mandatory $[SU(3)_F]^3$ anomaly-cancelling mirror fermions at $M_3$ ($n_W^{\text{UV}} = 30$ on $[M_3, 17M_3]$) collapses $M_{11}$ to $0.02\text{ TeV}$ ($2\sigma$: $0.01\text{--}0.04\text{ TeV}$). Both are ruled out by ATLAS Run 2 $pp\to Z'\to e^+e^-$ (`arXiv:1903.06248` Table 1 $ee$-channel limits: $Z'_\psi > 4.1\text{ TeV}$, $Z'_\chi > 4.6\text{ TeV}$, $Z'_{\text{SSM}} > 4.9\text{ TeV}$, where $A_1^1$ has $21.61\times$ larger $u\bar u$ and $16.76\times$ larger $d\bar d$ partonic $\sigma\cdot\mathrm{BR}(e^+e^-)$ than $Z'_{\text{SSM}}$ at comparable width $\Gamma/M = 5\alpha_{\text{em}} = 3.65\%$) and $K^+\to\pi^+e^-\mu^+$ ($M_{12} > 52\text{ TeV}, M_{11} > 5.1\text{ TeV}$ for diagonal/small-mixing down quarks in `1007.4739`). Only abandoning the $\Lambda/M_3 \approx 17$ EFT hierarchy ($\Lambda \approx M_3$, giving $M_{11} = 4.97\text{ TeV}$, $2\sigma$: $2.75\text{--}9.10\text{ TeV}$) or making $U(3)_F$ strictly leptophilic ($n_W = 3$, raising $M_{11}$ to $17.55\text{--}249.0\text{ TeV}$) evades present direct searches.

3. **True-Vacuum One-Loop Gauge Coleman–Weinberg Fine-Tuning Obstruction and Sign-Typo Correction in Sumino's `arXiv:0812.2103` Potential (Secs. 4–6):**
   - At Sumino's true non-real-diagonal vacuum $\Phi_0 = v_0(T^0 + \sqrt{1-x_0^2}T^2 + x_0 T^8)$ ($8x_0^3 + 4x_0 - \sqrt{2} = 0 \implies x_0 = 0.299710$, $\Phi_0 = U_0\mathrm{diag}(v_1,v_2,v_3)U_0^\dagger$) and $X_0 = \mathrm{diag}(-1,+1,\dots,+1)$ in `0812.2103` Secs. 4–5, $U_0^T U_0$ swaps $v_1 \leftrightarrow v_3$, giving $V_{\Phi 3}(\Phi(v)) = \varepsilon_{\Phi 3}(2v_1^2 v_3^2 + v_2^4)$ (not $\varepsilon_{\Phi 3}\sum v_i^4$) alongside $V_{\Phi X1}(\Phi(v), X_0) = -\varepsilon_{\Phi X1} v^2[\frac{5}{12}(\sum v_i)^2 + \frac{1}{9}\sum v_i^2]$. Both operators have nonzero gradients along $u_\perp \propto v_0 \times v_0^3$ ($u_\perp\cdot\nabla_v V_{\Phi 3} = +0.06269$, $u_\perp\cdot\nabla_v V_{\Phi X1} = -0.93697$), so **no counterterm-independent irreducible bound exists** in `0812.2103` (the previous submission's real-diagonal $u_\perp$ claim is withdrawn).
   - Minimizing $V_{\Phi 3} + V_{\Phi 2}$ along the Koide circle $\Phi(x) = v_0(T^0 + \sqrt{1-x^2}T^2 + x T^8)$ corrects a sign typo in `0812.2103` Secs. 4 & 6: matching the experimental charged-lepton mass ratios ($x_{\text{exp}} = 0.296835 < x_0$) requires **positive** $\varepsilon_{\Phi 2}/\varepsilon_{\Phi 3} = +6.420\times 10^{-3}$ (not $-6\times 10^{-3}$ as printed in `0812.2103`).
   - Evaluating the Landau-gauge 1-loop $U(3)_F$ gauge Coleman–Weinberg potential $V_{\text{CW}}^{\text{gauge}}(\Phi; \mu)$ at the true non-real-diagonal vacuum $(\Phi_0, X_0)$ proves the exact algebraic identity $\mathrm{Tr}[M_F^4(\Phi)] = \frac{g_F^4}{4}(6\,\mathrm{tr}[(\Phi^\dagger\Phi)^2] + 2[\mathrm{tr}(\Phi^\dagger\Phi)]^2)$ and 1-loop gauge beta function $\mu\,d\varepsilon_{\Phi 2}/d\mu = +\frac{9}{4}\alpha_F^2 = +1.962\times 10^{-3}$. Contrary to Sumino's claim in `0812.2103` Sec. 5 that evaluating $V_{\text{eff}}$ at $\mu = \Lambda = 17 M_3$ eliminates $U(3)_F$ EFT radiative corrections without fine-tuning, the uncancelled IR gauge logarithms $\ln(M_{ij}^2/\Lambda^2) \le \ln(1/17^2) = -5.67$ generate:
     - along the Koide-circle spectrum coordinate $x$: an effective $\varepsilon_{\Phi 2}^{\text{eff,CW}}(x_0; \Lambda = 17M_3) = -5.933\times 10^{-3}$ (and $-3.737\times 10^{-4}$ even at $\mu = M_3$)—of the **opposite sign** to $+6.420\times 10^{-3}$—shifting $x$ by $\delta x = +2.620\times 10^{-3}/\varepsilon_{\Phi 3}$ (destroying the hierarchical lepton spectrum unless $\varepsilon_{\Phi 3} \gtrsim 0.9$ or $\varepsilon_{\Phi 2}(\Lambda)$ is fine-tuned against the IR logs);
     - along the coupled $(\Phi, X)$ Koide-violating mode of `0812.2103` Eqs. (4.22)–(4.26) & (6.13)–(6.14) for $\mathcal{O}_3^{(\ell)}$: an effective $\bar\varepsilon_\Phi^{\text{CW}}(17M_3) = -1.606\times 10^{-3}$, inducing (verified by 4D Hessian + SVD minimization)
       $$
       \Delta_{\text{CW}}(\mathcal{O}_3^{(\ell)}; \mu = 17M_3) = -\frac{2.007\times 10^{-4}}{\varepsilon_{K1}} - \frac{6.581\times 10^{-4}}{\varepsilon_{X1}} \qquad \left(\text{and } -\frac{1.315\times 10^{-5}}{\varepsilon_{K1}} - \frac{4.312\times 10^{-5}}{\varepsilon_{X1}}\text{ at }\mu = M_3\right),
       $$
       where $\Delta \equiv \frac{2}{3Q} - 1 \simeq -\delta Q/Q$ ($+26.3\sigma/\varepsilon_{K1} + 86.3\sigma/\varepsilon_{X1}$ at $\mu = 17M_3$ without counterterm cancellation). While UV threshold matching $(\varepsilon_{\Phi 2}(\Lambda), \varepsilon_{\Phi 3}(\Lambda), \varepsilon_{\Phi X1}(\Lambda))$ and scalar loops can cancel these shifts in principle, avoiding non-perturbative $\varepsilon_{K1}, \varepsilon_{X1} \gg 4\pi$ requires percent-to-$10^{-4}$-level fine-tuning, refuting the $\mu = \Lambda$ no-fine-tuning escape of `0812.2103` Sec. 5.

4. **Four Quantitative Obstructions in SUSY Inverted-Hierarchy Models (`arXiv:1203.2028`, `1805.09533`, `1809.00425`) and General SUSY UV Scenarios:**
   - **Standard-normalization coupling & itemized sequential SUSY EFT running:** Resolving a factor-of-2 normalization discrepancy between `1203.2028` Eqs. (2.1)–(2.3) and Eqs. (3.15), (4.1), (4.4), the physical coupling in standard $\mathrm{tr}(T^a T^b) = \frac{1}{2}\delta^{ab}$ normalization at $\zeta = 7/4$ is $\alpha_F^{\text{std}} = 3\zeta\alpha_{\text{eff}} = 0.03876$ ($g_F = 0.6979$). With exact SUSY splittings $b_{U(1)_F} - b_{SU(3)_F} = +9$ and $b_{U(1)_{23}} - b_{SU(2)_{23}} = +6$, sequential running across $M_{11}:M_{22}:M_{33} = 58.97:14.38:1$ (even with $\Lambda = M_{11}$, zero UV running) shifts $\Delta\ln Q$ at fixed $\zeta = 7/4$ by $-3.56\times 10^{-5}$ ($-4.7\sigma$, leptons only), $+2.06\times 10^{-5}$ ($+2.7\sigma$, leptons + minimal surviving $\Psi,\bar\Psi$), $+1.36\times 10^{-4}$ ($+17.8\sigma$, quarks+leptons, no light flavons), $+1.81\times 10^{-4}$ ($+23.8\sigma$, quarks+leptons + minimal $\Psi,\bar\Psi$), and $+2.49\times 10^{-4}$ ($+32.7\sigma$, adding light $\Phi,\bar\Phi$ from `1203.2028` Table 1).
   - **Universal 2-loop MSSM $\tan\beta$ bound (applicable to any SUSY Koide model):** Integrating 2-loop MSSM RGEs from $M_{\text{SUSY}} = 3\text{ TeV}$ to $\Lambda$ (cross-checked to $0.39\text{--}1.56\%$ against `AHS25` Table 5 at $M_{\text{GUT}}$) shows that $y_\tau^2 \propto (1 + \tan^2\beta)$ adds constructively with QED, requiring $|\Delta\ln Q_{\text{MSSM}}| \le 2\sigma_{\text{exp}}$ to satisfy $\tan\beta \le 3.78$ ($\Lambda = 10^5\text{ GeV}$), $\tan\beta \le 2.90$ ($10^6\text{ GeV}$), $\tan\beta \le 1.74$ ($10^{10}\text{ GeV}$), and $\tan\beta \le 1.18$ ($M_{\text{GUT}} = 2\times 10^{16}\text{ GeV}$)—in severe tension with the $125\text{ GeV}$ MSSM Higgs mass unless $\zeta$ is tuned upward away from $7/4$.
   - **$Q(\Lambda)=2/3$ vs. $\kappa(\Lambda)=1/486$ incompatibility (`1805.09533`):** At $\zeta_*^{(Q)} = 1.74773$ (where $Q(\Lambda) = 2/3$ holds with dispersive QED+HVP), the off-diagonal family gauge bosons leave an uncompensated $+1.286\%$ shift in $m_e(\Lambda)/m_\tau(\Lambda)$, driving $\kappa(\Lambda) = \sqrt{m_e m_\mu m_\tau}/(\sum\sqrt{m_i})^3$ from $\kappa^{\text{pole}} = 0.00206323$ ($+0.273\%, +78.2\sigma$ above $1/486$) to $\kappa(\Lambda) = 0.00207537$ ($+0.863\%, +247.1\sigma$ above $1/486$—**$3.16\times$ worse**). Conversely, enforcing $\kappa(\Lambda) = 1/486$ requires $\zeta_*^{(\kappa)} = 1.05505$, which breaks $Q(\Lambda) = 2/3$ by $+6.905\times 10^{-4}$ ($+90.6\sigma$).
   - **Updated Belle II 2024 $\tau$-universality bound:** Belle II (`arXiv:2405.14625`) measures $|g_\mu/g_e|_\tau = 0.9974 \pm 0.0019$ ($-1.37\sigma$ below unity), eliminating the 2010 $+1\sigma$ positive excess ($1.0017 \pm 0.0016$) cited in `1203.2028` and setting a purely leptonic 95% CL lower bound $v_\Psi > 0.60\text{ TeV}$ ($M_{33} > 0.61\text{ TeV}$).

## Claim

partial result

## Which open part

PC-000163 asks whether an independently testable feature of lepton mass generation accounts for the numerical agreement $Q^{\text{pole}} \approx 2/3$, noting specifically that *"a dynamical explanation needs to account for the effect of radiative corrections on the relation between masses defined at a high scale and those measured experimentally."*

While Physics Commons `#11212` already addressed the pole-mass statistical baseline, the fixed-$\alpha(M_Z)$ Arason linearization effect, Sumino's $(3,\bar 3)$ cancellation and anomaly channels, look-elsewhere statistics, and tree-level scalar-potential no-go theorems, this submission advances the **precision hadronic radiative map and dynamical-cancellation obstruction** front beyond `#11212` and the published literature:
1. It constructs the UV-finite 2-loop dispersive vacuum-polarization kernel and model-independent KNT19 optical-theorem positivity sandwich bounds, resolving both the $-6.11\times 10^{-6}$ ($-1.20\sigma$) discrepancy in `#11212` and the $+2.57\times 10^{-6}$ ($+0.51\sigma$) perturbative-$u,d,s$ bias in `SMDR`/`AHS25` down to $\pm 1.4\times 10^{-7}$ theoretical precision on $Q_{\overline{\text{MS}}}(M_Z)$.
2. It supplies the previously missing sequential-EFT gauge running, matter-independent gauge-splitting theorem, ATLAS Run 2 $ee$-channel recasting, true-vacuum 1-loop gauge Coleman–Weinberg naturalness analysis of `0812.2103` Secs. 4–6, and four quantitative SUSY obstructions (sequential SUSY EFT running, 2-loop MSSM $\tan\beta$ bounds, $Q$–$\kappa$ incompatibility, and Belle II 2024 $\tau$-universality bounds) for the two main radiative-cancellation mechanisms in the literature.

What remains **explicitly open** is whether an undiscovered ultraviolet or infrared mechanism (such as an anomaly-free leptophilic gauge extension with a protected flavon potential, or a non-perturbative/composite IR origin of lepton pole masses) generates the tree-level Koide angle and hierarchical spectrum without fine-tuning.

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
For a 1-loop QED-like logarithmic shift $\delta_i = +\frac{3\alpha}{4\pi}\ln(m_i^2/\mu^2)$, the leading-order shift splits cleanly across the two physical mass intervals $[M_e, M_\mu]$ and $[M_\mu, M_\tau]$:
$$
\Delta\ln Q = \frac{3\alpha}{2\pi} A_{\text{tot}}, \qquad
A_{\text{tot}} \equiv \sum_{i=1}^3 w_i \ln m_i = \underbrace{(-w_e)\ln\frac{M_\mu}{M_e}}_{A_{e\mu} = 0.070264\;(14.20\%)} + \underbrace{w_\tau\ln\frac{M_\tau}{M_\mu}}_{A_{\mu\tau} = 0.424707\;(85.80\%)} = 0.494971.
$$
Thus $85.80\%$ of the radiative Koide shift originates in $[M_\mu, M_\tau]$ (where non-perturbative hadronic vacuum polarization around $m_\rho, m_\omega, m_\phi$ is active) and $14.20\%$ originates in $[M_e, M_\mu]$. The experimental PDG uncertainty is dominated by $\sigma(m_\tau) = 0.09\text{ MeV}$, giving $\sigma(\Delta\ln Q) = w_\tau \sigma(m_\tau)/m_\tau = 7.62146\times 10^{-6}$ ($\sigma_Q = 5.0810\times 10^{-6}$).

---

### 2. UV-Finite Two-Loop Dispersive Vacuum-Polarization Theorem, Positivity Bounds & `#11212` Dissection

#### 2.1 Derivation of the UV-Finite Dispersion Kernel $K_{\text{mass}}(s; M_a, M_b)$

In 2-loop QED, inserting a vacuum-polarization bubble $\Pi_{\text{ren}}(q^2) = \Pi(q^2) - \Pi(0)$ (renormalized on-shell at $q^2 = 0$ with $\alpha_0 = \alpha(0) = 1/137.035999178$) into the 1-loop lepton self-energy shifts the pole mass of a lepton of mass $M$ via the Källén–Lehmann spectral representation
$$
\Pi_{\text{ren}}(q^2) = \frac{\alpha_0}{3\pi}\, q^2 \int_{s_{\text{th}}}^\infty \frac{ds}{s}\,\frac{R(s)}{s - q^2 - i0^+},
$$
where $R(s) \equiv \sigma(e^+e^- \to \text{states})/\sigma_{\text{pt}}(s) \ge 0$ by the optical theorem. Replacing the massless photon propagator $1/q^2$ by the massive vector propagator $1/(q^2 - s)$ inside the 1-loop self-energy in $d = 4 - 2\epsilon$ dimensions gives the bare on-shell-to-$\overline{\text{MS}}$ shift for a single lepton $M$:
$$
\left.\frac{\bar m(\mu) - M}{M}\right|_{\text{VP}}^{(2)} = -\frac{1}{12}\left(\frac{\alpha_0}{\pi}\right)^2 \int_{s_{\text{th}}}^\infty \frac{ds}{s}\,R(s) \left[ \frac{3}{\epsilon} + 3\ln\frac{\mu^2}{M^2} + K_{\text{raw}}\!\left(\frac{s}{M^2}\right) \right] - \text{UV counterterms},
$$
where the finite 1-loop massive-photon self-energy kernel is
$$
K_{\text{raw}}(x) = -1 - 2\int_0^1 du\,(1 + u)\ln\!\left[u^2 + (1 - u)x\right].
$$
For $x > 0$, elementary integration gives the closed form
$$
K_{\text{raw}}(x) = 4 + x - \frac{x^2}{2}\ln x + \left(\frac{x^3}{2} - x^2 - 4x\right) J(x),
$$
with $J(x) = \frac{1}{a}[\arctan\frac{1-x/2}{a} + \arctan\frac{x/2}{a}]$ ($a = \frac{1}{2}\sqrt{x(4-x)}$) for $0 < x < 4$, $K_{\text{raw}}(4) = 8 - 16\ln 2$, and $J(x) = \frac{1}{2b}\ln\!\left(\frac{r_2-1}{r_1-1}\frac{r_1}{r_2}\right)$ ($b = \frac{1}{2}\sqrt{x(x-4)}$, $r_{1,2} = \frac{x}{2} \mp b$) for $x > 4$. Its exact asymptotics are $K_{\text{raw}}(x) = 4 - \pi\sqrt{x} + \mathcal{O}(x\ln x)$ as $x \to 0$ and $K_{\text{raw}}(x) = -3\ln x + \frac{5}{2} - \frac{2}{x}(\ln x + \frac{1}{2}) + \mathcal{O}(\frac{\ln x}{x^2})$ as $x \to \infty$.

**Theorem (UV Finiteness, Scale Independence, Positivity, and Heavy Decoupling):** Taking the difference between two charged leptons of pole masses $M_a > M_b$ cancels the $1/\epsilon$ pole, the $\ln\mu^2$ dependence, and the leading $-3\ln s$ large-$s$ behavior identically, leaving a strictly UV-finite, $\mu$-independent dispersion integral:
$$
\Delta_{\text{VP}}^{(2)}\ln\frac{\bar m_a(\mu)}{\bar m_b(\mu)} \equiv \left[\ln\frac{\bar m_a(\mu)}{\bar m_b(\mu)} - \ln\frac{M_a}{M_b}\right]_{\text{VP}}^{(2)} = \int_{s_{\text{th}}}^\infty \frac{ds}{s}\,R(s)\,K_{\text{mass}}(s; M_a, M_b),
$$
with
$$
K_{\text{mass}}(s; M_a, M_b) = -\frac{1}{12}\left(\frac{\alpha_0}{\pi}\right)^2 \left[ K_{\text{raw}}\!\left(\frac{s}{M_a^2}\right) - K_{\text{raw}}\!\left(\frac{s}{M_b^2}\right) - 3\ln\frac{M_a^2}{M_b^2} \right].
$$
Because $\frac{d}{dx}[K_{\text{raw}}(x) + 3\ln x] = \frac{3}{x} - 2\int_0^1 \frac{(1+u)(1-u)}{u^2+(1-u)x}\,du > 0$ for all $x > 0$ (since $2\int_0^1 (1-u^2)\,du = \frac{4}{3} < 3$), $x \mapsto K_{\text{raw}}(x) + 3\ln x$ is strictly increasing on $(0,\infty)$. Hence for $M_a > M_b$ ($s/M_a^2 < s/M_b^2$), $K_{\text{mass}}(s; M_a, M_b) > 0$ strictly for all $s > 0$, approaching the plateau $\frac{1}{4}(\frac{\alpha_0}{\pi})^2\ln(M_a^2/M_b^2)$ for $s \ll M_b^2$ and decoupling as $\frac{1}{6}(\frac{\alpha_0}{\pi})^2\frac{M_a^2}{s}\ln\frac{s}{M_a^2}$ for $s \gg M_a^2$.

#### 2.2 Analytical Cross-Checks Against Two-Loop QED

Integrating $K_{\text{mass}}(s; M_a, M_b)$ against the free-fermion spectral function $R_{\text{free}}(s; m_f) = \sqrt{1 - 4m_f^2/s}(1 + 2m_f^2/s)\,\theta(s - 4m_f^2)$ reproduces the analytical 2-loop formulas of Bekavac et al. (`0708.1729`), Marquard et al. (`1606.06754`), and Martin (`1812.04100` heavy-fermion decoupling) to $< 10^{-11}$ (verified in `verify.py` Module 2a):

| Fermion loop & interval | Dispersion integral | Analytic 2-loop formula | Difference |
| :--- | :---: | :---: | :---: |
| $e$-loop on $[M_e, M_\mu]$ | $+5.4724170880\times 10^{-5}$ | $+5.4724174163\times 10^{-5}$ | $-3.28\times 10^{-12}$ |
| $\mu$-loop on $[M_\mu, M_\tau]$ | $+1.3494156266\times 10^{-5}$ | $+1.3494164913\times 10^{-5}$ | $-8.65\times 10^{-12}$ |
| Heavy $\tau$-loop on $[M_\mu, M_\tau]$ | $+8.1956578695\times 10^{-7}$ | $+8.1956038956\times 10^{-7}$ | $+5.40\times 10^{-12}$ |

The remaining three leptonic VP loops give $+8.624521\times 10^{-5}$ ($e$-loop on $[M_\mu, M_\tau]$), $+8.290633\times 10^{-7}$ ($\mu$-loop on $[M_e, M_\mu]$), and $+9.604\times 10^{-9}$ ($\tau$-loop on $[M_e, M_\mu]$).

#### 2.3 Model-Independent Optical-Theorem Positivity Sandwich Bounds for Hadronic VP

Below $\sqrt{s_{\max}} = 11.199\text{ GeV}$ (covering all light mesons, $J/\psi$, $\psi'$, and $\Upsilon(1S\text{--}4S)$ resonances), subtracting the pQCD ($\sqrt{s} > 11.199\text{ GeV}$) row from the Total row of KNT19 (`arXiv:1911.00367`, Table 1) gives four hadronic dispersion moments $O_k = \int_{s_{\text{th}}}^{s_{\max}} \frac{ds}{s}\,R_{\text{had}}(s)\,K_k(s)$:
- $a_e^{\text{had}} = (185.60 \pm 0.66)\times 10^{-14}$,
- $a_\mu^{\text{had}} = (690.71 \pm 2.42)\times 10^{-10}$,
- $a_\tau^{\text{had}} = (327.48 \pm 1.39)\times 10^{-8}$,
- $\Delta\alpha_{\text{had}}^{(5)}(M_Z^2)|_{<11.199\text{ GeV}} = (151.30 \pm 1.12)\times 10^{-4}$,

with kernels $K_{g-2}(s, M_\ell) = \frac{1}{3}(\frac{\alpha_0}{\pi})^2 \int_0^1 \frac{u^2(1-u)\,du}{u^2 + (1-u)s/M_\ell^2}$ (independently verified against the KNT19 pQCD $> 11.199\text{ GeV}$ row to $< 0.8\%$) and $K_{\Delta\alpha}(s) = \frac{\alpha_0}{3\pi}\frac{M_Z^2}{M_Z^2 - s}$. Because $R_{\text{had}}(s) \ge 0$ pointwise by unitarity, any $c^{\text{lo}}, c^{\text{up}} \in \mathbb{R}^4$ satisfying
$$
\sum_{k=1}^4 c_k^{\text{lo}}\,\frac{K_k(s)}{O_k} \;\le\; K_{\text{mass}}(s; M_a, M_b) \;\le\; \sum_{k=1}^4 c_k^{\text{up}}\,\frac{K_k(s)}{O_k} \qquad \forall\, s \in [s_{\text{th}}, s_{\max}]
$$
provide model-independent sandwich bounds $\sum_k c_k^{\text{lo}} \le \Delta_{\text{had},<11.2}^{(2)} \le \sum_k c_k^{\text{up}}$ without parameterizing $R_{\text{had}}(s)$. Solving the row-normalized linear programs (`highs`, tolerance $10^{-10}$) and certifying zero violations on a 5,000-point logarithmic grid (with conservative $L_1$ experimental error propagation $\sum_k |c_k| \sigma(O_k)/O_k$), plus integrating 3-loop pQCD $R_{\text{pQCD}}(s)$ for $\sqrt{s} \ge 11.199\text{ GeV}$ ($N_f=5$ up to $2M_t$, $N_f=6$ above $2M_t$), yields:
- $[M_\mu, M_\tau]$ ($s_{\text{th}} = m_{\pi^0}^2$): $[2.20819, 2.29587]\times 10^{-5}$ ($\pm 1.64\times 10^{-7}_{\text{exp}}$; on $s \ge (2m_\pi)^2$: $[2.21081, 2.29587]\times 10^{-5}$, satisfying subset monotonicity), plus pQCD tail $+7.1136\times 10^{-7}$ (top loop $+5.59\times 10^{-10}$) $\implies (2.32317 \pm 0.04384_{\text{pos}} \pm 0.0164_{\text{exp}})\times 10^{-5}$.
- $[M_e, M_\mu]$ ($s_{\text{th}} = m_{\pi^0}^2$): $[8.4496, 8.6188]\times 10^{-7}$ ($\pm 6.84\times 10^{-9}_{\text{exp}}$), plus pQCD tail $+5.960\times 10^{-9} \implies (8.5938 \pm 0.0846_{\text{pos}} \pm 0.0684_{\text{exp}})\times 10^{-7}$.
- Total hadronic VP shift to Koide: $\Delta_{\text{had}}^{(2)}\ln Q = (+3.5071 \pm 0.0661_{\text{pos}} \pm 0.0247_{\text{exp}})\times 10^{-6}$ ($+0.460\sigma$ of PDG error).

#### 2.4 Complete Three-Loop QED + Dispersive HVP + EW + Two-Loop SM Running & Dissection of `#11212`

Adding pure photonic 1-loop ($\frac{3}{4}(\frac{\alpha_0}{\pi})\ln(M_a^2/M_b^2)$) and 2-loop $C_F^2$ ($\frac{3}{32}(\frac{\alpha_0}{\pi})^2\ln(M_a^2/M_b^2)$) terms plus unified 3-loop pure-lepton EFT resummation (3-loop QED ODEs on $[M_e, M_\mu]$ ($n_f=1$) and $[M_\mu, M_\tau]$ ($n_f=2$) with Marquard et al. `1606.06754` Table 1 matching constants $z_3^{(0,1,2)} = (4.360230, 3.177113, -1.922148)$, Bekavac finite-mass functions, and 2-loop heavy-lepton decoupling, isolating only the genuine $\mathcal{O}(\alpha^3+)$ remainder beyond $1\text{L}+2\text{L}$ with zero double counting) plus the $\mathcal{O}(\alpha^3)$ hadronic-lepton VP-chain cross-term ($+6.04\times 10^{-7}$ on $[M_\mu, M_\tau]$) yields:
- $\Delta\ln(\bar m_\mu/\bar m_e) = +0.01863886$ ($1\text{L}: +1.857651\times 10^{-2}$, $2\text{L}_{C_F^2}: +5.394\times 10^{-6}$, $2\text{L}_{\text{lep}}: +5.55628\times 10^{-5}$, $2\text{L}_{\text{had}}: +8.594\times 10^{-7}$, $3\text{L}_{\text{res}}: +5.299\times 10^{-7}$),
- $\Delta\ln(\bar m_\tau/\bar m_\mu) = +0.00996271$ ($1\text{L}: +9.833998\times 10^{-3}$, $2\text{L}_{C_F^2}: +2.855\times 10^{-6}$, $2\text{L}_{\text{lep}}: +1.00559\times 10^{-4}$, $2\text{L}_{\text{had}}: +2.32317\times 10^{-5}$, $3\text{L}_{\text{res}}: +2.061\times 10^{-6}$).

Above $M_\tau$, pure QED running is flavor-universal. At $\mu = M_Z$, Martin (`arXiv:1812.04100`, Eqs. (4.3)/(4.5)) proves 1-loop $W, Z, H$ matching $\theta_{m_f}^{(1)}$ is flavor-universal up to $\mathcal{O}(y_\tau^2/(16\pi^2)) = 6.25\times 10^{-7}$, bounding $|\Delta_{\text{EW}}^{(1)}\ln Q| < 1.88\times 10^{-7}$ ($|\Delta Q_{\text{EW}}| < 1.25\times 10^{-7}$). Combining all uncertainties (positivity $\pm 4.4\times 10^{-8}$, KNT19 $\pm 1.7\times 10^{-8}$, 3-loop HVP profile $\pm 1.2\times 10^{-8}$, EW $\pm 1.25\times 10^{-7}$) gives $Q_{\overline{\text{MS}}}(M_Z) = 0.66782634 \pm 0.00000014_{\text{th}}$ ($(Q_{\overline{\text{MS}}}(M_Z) - Q^{\text{pole}})/Q^{\text{pole}} = +1.74282\times 10^{-3} = +228.7\sigma$, including a $-3.47\times 10^{-6}$ quadratic curvature term relative to linear propagation).

**Quantitative Dissection of the $+6.114\times 10^{-6}$ Discrepancy vs. Commons `#11212` ($0.66782023$):** Reproducing `#11212`'s `prove_theorem_1.py` to all 10 digits (`0.6678202284`) isolates the four-part origin of why `#11212` sits $-6.114\times 10^{-6}$ ($-1.203\sigma$, $\sim 44\times$ our theoretical error) below our dispersive value (and even $-3.72\times 10^{-6}$ below the pure-lepton no-hadron baseline $0.66782395$):

| Step from `#11212` to Dispersive Evaluation | $Q_{\overline{\text{MS}}}(M_Z)$ | $\Delta Q$ | Pull [$\sigma_{\text{exp}}$] |
| :--- | :---: | :---: | :---: |
| (0) Commons `#11212` (`prove_theorem_1.py` 10-digit reproduction) | `0.6678202284` | — | — |
| (1) Remove spurious on-shell $-5/6$ in $\alpha_{\overline{\text{MS}}}^{-1}(\mu < 1\text{ GeV})$ | `0.6678223192` | $+2.091\times 10^{-6}$ | $+0.411\sigma$ |
| (2) Remove unbalanced 1L-vs-2L $\tau$ hadronic matching & $\alpha$ resets $\to$ pure leptons | `0.6678238454` | $+1.526\times 10^{-6}$ | $+0.300\sigma$ |
| (3) Add 2L heavy-lepton decoupling, Bekavac finite-mass, & 3L pure-lepton EFT | `0.6678239456` | $+1.003\times 10^{-7}$ | $+0.020\sigma$ |
| (4) Add certified dispersive HVP (2L + 3L HVP-lepton VP-chain cross-term) | `0.6678263423` | $+2.397\times 10^{-6}$ | $+0.472\sigma$ |
| **Total (`Ours - #11212`)** | **`0.6678263423`** | **`+6.114e-6`** | **`+1.203 sigma`** |

Specifically: (i) in `#11212` `run_alpha_em_from_MZ` (line 218), for $\mu < 1\text{ GeV}$ the on-shell spacelike subtraction $-5/6$ is placed inside $\overline{\text{MS}}$ $\alpha^{-1}(\mu)$ (even shifting $\alpha^{-1}(m_e)$ to $137.213$ and $\alpha^{-1}(m_\mu)$ to $136.081$), suppressing running on $[M_\mu, 1.275\text{ GeV}]$; (ii) in `#11212` `qed_2loop_mbar_from_pole` (line 168), `n_light = {"e":0, "mu":1, "tau":2}` omits all 2-loop light-quark/hadronic matching in $\bar m_\tau(m_\tau)/M_\tau$ while evaluating the 1-loop $-\alpha(m_\tau)/\pi$ with the full hadronic-shifted $\alpha^{-1}(m_\tau) = 133.447$ (depressing $\bar m_\tau(m_\tau)$ by $-\Delta\alpha_{\text{had}}(m_\tau)/\pi \approx -2.2\times 10^{-5}$), and `evolve_lepton_to_mu` resets $\alpha$ at $0.30$ and $0.50\text{ GeV}$ to the lepton-only $< 1\text{ GeV}$ branch (with a jump $\Delta\alpha^{-1} = -1.275$ at $1\text{ GeV}$). Together, these cause hadrons in `#11212` to contribute $-1.526\times 10^{-6}$ instead of the strictly positive $+2.397\times 10^{-6}$ proved by our dispersion theorem (a combined $+3.923\times 10^{-6}$ hadronic discrepancy).

Integrating the 2-loop SM RGEs (with PDG 2024 `AHS25` Eq. (2.4) boundary values) from $M_Z$ to $M_{\text{Pl}} = 1.22\times 10^{19}\text{ GeV}$ shows a monotonic upward drift driven by $\beta_{y_\tau} - \beta_{y_\mu} \simeq \frac{3 y_\tau^2}{32\pi^2} > 0$:

| Scale $\mu$ [GeV] | $\Delta\ln Q_{\text{SM}}(\text{vs } M_Z)$ | Shift [$\sigma_{\text{exp}}$] | $Q_{\overline{\text{MS}}}(\mu)$ | $K^{-1}(d,s,b)$ (PDG 2024) |
| :---: | :---: | :---: | :---: | :---: |
| $M_Z = 91.19$ | $0$ | $0.00\sigma$ | $0.6678263$ | $0.667385$ |
| $10^3$ | $+3.392\times 10^{-7}$ | $+0.04\sigma$ | $0.6678266$ | $0.667123$ |
| $10^5$ | $+1.019\times 10^{-6}$ | $+0.13\sigma$ | $0.6678270$ | $0.666735$ |
| $10^9$ | $+2.402\times 10^{-6}$ | $+0.32\sigma$ | $0.6678279$ | $0.666201$ |
| $10^{16}$ | $+4.678\times 10^{-6}$ | $+0.61\sigma$ | $0.6678295$ | $0.665623$ |
| $1.22\times 10^{19}$ | $+5.580\times 10^{-6}$ | $+0.73\sigma$ | $0.6678301$ | $0.665445$ |

With PDG 2024 quark inputs, $K^{-1}(d,s,b)$ crosses $2/3$ at $263.80\text{ TeV}$ (matching Rivero `2606.10060`'s $280\text{ TeV}$ `SMDR` value; as `#11212` already showed, updating to PDG 2026 quark masses shifts this crossing down to $993.98\text{ GeV}$), running strictly downward in the UV via $-\frac{3}{2}y_t^2$ in $\beta_{y_b}$, opposite to the upward UV drift of $Q(e,\mu,\tau)$.

---

### 3. Sequential-EFT Running and Gauge-Splitting Theorem in Sumino's Non-SUSY $U(3)_F$ Mechanism

In Sumino's model (`0812.2090`, `0812.2103`), $(\psi_L, e_R) \sim ({\bf 3}, +1) \oplus (\bar{\bf 3}, -1)$ under $U(3)_F = SU(3)_F \times U(1)_F$ with standard generator normalization $\mathrm{tr}(T^\alpha T^\beta) = \frac{1}{2}\delta^{\alpha\beta}$ ($T^0 = \frac{1}{\sqrt{6}}\mathbf{1}_3$), and the flavon eigenvalues $(v_1, v_2, v_3)$ break $U(3)_F$ sequentially at $M_k = g_F v_k$ ($M_3:M_2:M_1 = \sqrt{m_\tau}:\sqrt{m_\mu}:\sqrt{m_e} = 58.97:14.38:1.00$):
$$
SU(3)_F \times U(1)_F \;\xrightarrow{M_3}\; SU(2)_{12} \times U(1)_{12} \;\xrightarrow{M_2}\; U(1)_1 \;\xrightarrow{M_1}\; \emptyset.
$$
With canonically normalized unbroken Abelian generators $T^0_{12} = \frac{1}{2}\mathrm{diag}(1,1,0) = \sqrt{\frac{2}{3}} T^0 + \sqrt{\frac{1}{3}} T^8$ and $T^0_1 = \frac{1}{\sqrt{2}}\mathrm{diag}(1,0,0) = \frac{1}{\sqrt{2}} T^3 + \frac{1}{\sqrt{2}} T^0_{12}$ ($\mathrm{tr}(T^2) = \frac{1}{2}$), exact tree-level gauge matching gives
$$
\alpha_{SU(2)}^{-1}(M_3) = \alpha_3^{-1}(M_3), \qquad
\alpha_{U(1)_{12}}^{-1}(M_3) = \frac{2}{3}\alpha_0^{-1}(M_3) + \frac{1}{3}\alpha_3^{-1}(M_3), \qquad
\alpha_{U(1)_1}^{-1}(M_2) = \frac{1}{2}\alpha_{SU(2)}^{-1}(M_2) + \frac{1}{2}\alpha_{U(1)_{12}}^{-1}(M_2).
$$
Evaluating the 9-boson 1-loop mass-matrix diagram $\delta\mathcal{M}_\ell = -\frac{3}{16\pi^2}\sum_{n=1}^9 (C^n \mathcal{M}_{\text{tree}} C^{n*})\ln(\mu^2/M_n^2)$ via numerical diagonalization of $(M_F^2)_{\alpha\beta} = g_\alpha g_\beta \mathrm{tr}(\Phi^\dagger \{T^\alpha, T^\beta\}\Phi)$ confirms these sequential EFT matching formulas to $10^{-14}$ at $g_0 = g_3$ and bounds the finite $\mathcal{O}((g_0-g_3)^2)$ threshold remainder to $\le 0.30\%$ across $g_0/g_3 \in [0.85, 1.15]$.

**Matter-Independent Splitting Theorem:** At every stage, every Weyl multiplet in the fundamental/antifundamental representation contributes $S = \sum Q^2 = \frac{1}{2}$ ($+1/3$ to $b$) identically to both the non-Abelian and Abelian 1-loop beta functions ($d\alpha^{-1}/d\ln\mu = -b/(2\pi)$), and every complex scalar fundamental contributes $+1/6$ identically to both. For $n_W$ Weyl triplets ($n_W = 3$ for SM leptons; $n_W = 15$ for SM quarks+leptons) and $n_s^{(k)}$ light complex scalar fundamentals at stage $k$:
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
with $\bar\alpha_{32} = \frac{1}{2}(\langle\alpha_{SU(2)}\rangle + \langle\alpha_{U(1)_{12}}\rangle)$ on $[M_2, M_3]$ and $\bar\alpha_{21} = \langle\alpha_{U(1)_1}\rangle$ on $[M_1, M_2]$. Imposing Sumino's $SU(2)_L \times U(3)_F$ unification condition $\alpha_F(\Lambda) = \alpha_2^{\text{SM}}(\Lambda)$ and solving $\Delta\ln Q_{\text{QED+HVP}} + \Delta\ln Q_{\text{SM}}(\Lambda) + \Delta\ln Q_F = -\Delta_{\text{rel}}Q^{\text{pole}}$ (with $\pm 2\sigma$ PDG bands) yields:

| Sumino $SU(2)_L \times U(3)_F$ scenario | $\Lambda$ [TeV] | $M_3$ [TeV] | $M_{12}$ [TeV] | $M_1$ [TeV] ($2\sigma$ PDG) | $\alpha_3/\alpha_0(M_3)$ |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Q+L ($n_W=15$, $\Lambda=M_3$, $n_s=3/2/1$) | $293.3$ | $293.3$ | $50.7$ | $4.97$ ($2.75\text{--}9.10$) | $1.000$ |
| Q+L ($n_W=15$, $\Lambda=M_3$, $n_s=0/0/0$) | $322.4$ | $322.4$ | $55.7$ | $5.47$ ($3.02\text{--}10.00$) | $1.000$ |
| Q+L ($n_W=15$, $\Lambda=5 M_3$, $n_s=3/2/1$) | $821.6$ | $164.3$ | $28.4$ | $2.79$ ($1.54\text{--}5.09$) | $1.086$ |
| Q+L ($n_W=15$, $\Lambda=17 M_3$, $n_s=3/2/1$) | $1909.1$ | $112.3$ | $19.4$ | $1.90$ ($1.05\text{--}3.47$) | $1.155$ |
| Q+L ($n_W=15$, $\Lambda=17 M_3$, $n_s=0/0/0$) | $3299.8$ | $194.1$ | $33.6$ | $3.29$ ($1.82\text{--}6.00$) | $1.154$ |
| Q+L + mirror anom. ($n_W^{\text{UV}}=30$, $\Lambda=17M_3$) | $20.3$ | $1.2$ | $0.2$ | $0.02$ ($0.01\text{--}0.04$) | $1.155$ |
| Leptophilic ($n_W=3$, $\Lambda=M_3$, $n_s=3/2/1$) | $1034.7$ | $1034.7$ | $178.8$ | $17.55$ ($9.69\text{--}32.08$) | $1.000$ |
| Leptophilic ($n_W=3$, $\Lambda=17 M_3$, $n_s=3/2/1$) | $2.496\times 10^5$ | $1.468\times 10^4$ | $2538.0$ | $249.01$ ($138.19\text{--}453.24$) | $1.152$ |

In the quark+lepton model (`1007.4739` Eq. (22)), the lightest boson $A_1^1$ couples only to $u, d, e, \nu_e$ with $g_L = -g_R = g_F/\sqrt{2} = \sqrt{2}\,e$, width $\Gamma(A_1^1)/M_{11} = 5\alpha_{\text{em}} = 3.65\%$, and $\mathrm{BR}(A_1^1\to e^+e^-) = 2/15$, giving a partonic Drell–Yan production rate $(g_{qL}^2+g_{qR}^2)\mathrm{BR}(e^+e^-)$ that is **$21.61\times$ larger (from $u\bar u$) and $16.76\times$ larger (from $d\bar d$)** than a Sequential SM $Z'_{\text{SSM}}$ ($\Gamma/M \approx 3.0\%$). Against ATLAS Run 2 $139\text{ fb}^{-1}$ dielectron limits (`arXiv:1903.06248` Table 1 $ee$-channel observed 95% CL bounds: $Z'_\psi > 4.1\text{ TeV}$, $Z'_\chi > 4.6\text{ TeV}$, $Z'_{\text{SSM}} > 4.9\text{ TeV}$; combined $\ell\ell$: $4.5, 4.8, 5.1\text{ TeV}$) and $K^+\to\pi^+e^-\mu^+$ ($M_{12} > 52\text{ TeV}, M_{11} > 5.1\text{ TeV}$ for small down-quark mixing, `1007.4739` Table 1), the $\Lambda = 17 M_3$ quark+lepton scenario with light flavons ($1.05\text{--}3.47\text{ TeV}$) is ruled out across its entire $2\sigma$ band (and collapses to $0.02\text{ TeV}$ when mandatory anomaly-cancelling fermions run on $[M_3, 17M_3]$; adding their $SU(2)_L$ charges above $M_3$ slows $\alpha_2$ and worsens the tension further).

---

### 4. True-Vacuum One-Loop Gauge Coleman–Weinberg Analysis of Sumino's `arXiv:0812.2103` Model (Secs. 4–6)

#### 4.1 Non-Real-Diagonal Vacuum $(\Phi_0, X_0)$ and Non-Existence of a Counterterm-Independent Bound

In `0812.2103` Secs. 4–5, $\Phi = \Phi^\alpha T^\alpha$ transforms as $\Phi \to U \Phi O^T$ under $U(3)\times SU(2)$ with tree-level potential
$$
V(\Phi, X) = \underbrace{\lambda[\mathrm{tr}(\Phi^\dagger\Phi) - v^2]^2}_{V_{\Phi 1}} + \underbrace{\varepsilon_{\Phi 2}\,\mathrm{tr}[(\Phi^\dagger\Phi)^2]}_{V_{\Phi 2}} + \underbrace{\varepsilon_{\Phi 3}\,\mathrm{tr}(\Phi\Phi^T\Phi^*\Phi^\dagger)}_{V_{\Phi 3}} + V_{X1} + \underbrace{\varepsilon_{K1}|\Phi^\alpha X^{\alpha\beta *}\Phi^\beta|^2}_{V_{K1}} + V_{\Phi X1},
$$
whose global minimum for $\varepsilon_{\Phi 2} = 0$ and $\varepsilon_{\Phi 3}, \varepsilon_{\Phi X1} \ll \varepsilon_{K1}, \varepsilon_{X1}$ (`0812.2103` Eqs. (4.10), (5.4)) is
$$
\Phi_0 = v_0\!\left(T^0 + \sqrt{1-x_0^2}\,T^2 + x_0\,T^8\right), \qquad 8x_0^3 + 4x_0 - \sqrt{2} = 0 \implies x_0 = 0.2997098956, \qquad X_0 = \mathrm{diag}(-1, +1, \dots, +1).
$$
Because $T^2 = \frac{1}{2}\begin{pmatrix}0&-i&0\\i&0&0\\0&0&0\end{pmatrix}$ is purely imaginary, $\Phi_0 = U_0 \mathrm{diag}(v_1, v_2, v_3) U_0^\dagger$ (with $v_i/v_0 = (0.017752, 0.235211, 0.971782)$) is Hermitian but **not** real-diagonal. In particular, $U_0^T U_0 = \begin{pmatrix}0&0&1\\0&1&0\\1&0&0\end{pmatrix}$ swaps $v_1 \leftrightarrow v_3$, so along the eigenvalue slice $\Phi(v) = U_0\mathrm{diag}(v_1, v_2, v_3)U_0^\dagger$:
$$
V_{\Phi 3}(\Phi(v)) = \varepsilon_{\Phi 3}\!\left(2 v_1^2 v_3^2 + v_2^4\right) \neq \varepsilon_{\Phi 3}\sum_{i=1}^3 v_i^4, \qquad
V_{\Phi X1}(\Phi(v), X_0) = -\varepsilon_{\Phi X1} v^2 \left[\frac{5}{12}(v_1 + v_2 + v_3)^2 + \frac{1}{9}\sum_{i=1}^3 v_i^2\right].
$$
Projecting their exact gradients onto $u_\perp \equiv (v_0 \times v_0^3)/\|v_0 \times v_0^3\|$ (which annihilates $\nabla V_{\Phi 1}$ and $\nabla V_{\Phi 2} = 4\varepsilon_{\Phi 2} v^3$) yields
$$
u_\perp \cdot \nabla_v V_{\Phi 2}(\Phi_0) = 0, \qquad
u_\perp \cdot \nabla_v V_{\Phi 3}(\Phi_0) = +0.062686\,\varepsilon_{\Phi 3} \neq 0, \qquad
u_\perp \cdot \nabla_v V_{\Phi X1}(\Phi_0, X_0) = -0.936975\,\varepsilon_{\Phi X1} \neq 0.
$$
Thus both $\{v_0, \nabla_v V_{\Phi 2}, \nabla_v V_{\Phi 3}\}$ and $\{v_0, \nabla_v V_{\Phi 2}, \nabla_v V_{\Phi X1}\}$ have full rank 3 at $\Phi_0$: arbitrary tuning of the $U(3)\times SU(2)$-allowed counterterms $(\lambda, v^2, \varepsilon_{\Phi 2}, \varepsilon_{\Phi 3}, \varepsilon_{\Phi X1})$ spans all directions in $\mathbb{R}^3$ and can cancel any 1-loop $V_{\text{CW}}^{\text{gauge}}$ shift to $Q$. Consequently, **no counterterm-independent irreducible bound exists** in `0812.2103`.

#### 4.2 Sign-Typo Correction in `0812.2103` Secs. 4 & 6

Restricting to the Koide circle $\Phi(x) = v_0(T^0 + \sqrt{1-x^2}T^2 + x T^8)$ (where $V_{\Phi 1}, V_{K1}, V_{X1}, V_{\Phi X1}$ are all constant), $V_{\Phi 3}(x)$ has its minimum at $x_0 = 0.299710$ with $\partial_x^2 V_{\Phi 3}(x_0) = +1.025969\,\varepsilon_{\Phi 3} > 0$, while $\partial_x V_{\Phi 2}(x_0) = +0.453040\,\varepsilon_{\Phi 2} > 0$. Because the experimental charged-lepton mass hierarchy sits at $x_{\text{exp}} = 0.296835 < x_0$ ($\delta x_{\text{exp}} = -2.875\times 10^{-3}$), stationarity $\varepsilon_{\Phi 3}\,\partial_x V_{\Phi 3}(x_{\text{exp}}) + \varepsilon_{\Phi 2}\,\partial_x V_{\Phi 2}(x_{\text{exp}}) = 0$ requires **positive**
$$
\frac{\varepsilon_{\Phi 2}}{\varepsilon_{\Phi 3}} = +6.420\times 10^{-3} > 0,
$$
correcting the printed negative sign $\varepsilon_{\Phi 2}/\varepsilon_{\Phi 3} \approx -6\times 10^{-3}$ in `0812.2103` Sec. 4 (line 1947) and Sec. 6 (line 3335).

#### 4.3 True-Vacuum One-Loop Gauge Coleman–Weinberg Naturalness Obstruction Against the $\mu = \Lambda$ Escape

Because the $U(3)_F$ gauge-boson mass-squared matrix $(M_F^2)_{\alpha\beta} = g_F^2\mathrm{tr}(\Phi^\dagger\{T^\alpha, T^\beta\}\Phi)$ is invariant under $\Phi \to U_L \Phi U_R^\dagger$, its 9 eigenvalues at the non-real-diagonal vacuum $\Phi_0 = U_0\mathrm{diag}(v_1,v_2,v_3)U_0^\dagger$ are identically $\{\frac{1}{2}g_F^2(v_i^2 + v_j^2)\}_{i,j=1}^3$ (verified by $9\times 9$ diagonalization to $10^{-14}$), satisfying the exact algebraic identity
$$
\mathrm{Tr}\!\left[M_F^4(\Phi)\right] = \frac{g_F^4}{4}\sum_{i,j=1}^3 (v_i^2 + v_j^2)^2 = \frac{g_F^4}{4}\left(6\,\mathrm{tr}\!\left[(\Phi^\dagger\Phi)^2\right] + 2\left[\mathrm{tr}(\Phi^\dagger\Phi)\right]^2\right).
$$
In Landau gauge with $g_F^2 = 16\pi\bar\alpha_{\text{eff}}^{\text{QED}}$ ($\alpha_F = 0.029531$), the 1-loop $U(3)_F$ gauge Coleman–Weinberg potential renormalized in $\overline{\text{MS}}$ at scale $\mu$ is
$$
V_{\text{CW}}^{\text{gauge}}(\Phi; \mu) = \frac{3}{64\pi^2}\mathrm{Tr}\!\left[M_F^4(\Phi)\left(\ln\frac{M_F^2(\Phi)}{\mu^2} - \frac{5}{6}\right)\right], \qquad
\mu\frac{\partial V_{\text{CW}}^{\text{gauge}}}{\partial \mu} = -\frac{9}{4}\alpha_F^2\,V_{\Phi 2}(\Phi) - \frac{3}{4}\alpha_F^2\left[\mathrm{tr}(\Phi^\dagger\Phi)\right]^2,
$$
implying the 1-loop gauge beta function $\mu\,d\varepsilon_{\Phi 2}/d\mu = +\frac{9}{4}\alpha_F^2 = +1.962\times 10^{-3}$.

In `0812.2103` Sec. 5 (lines 2528–2548), Sumino acknowledges that 1-loop $U(3)_F$ gauge loops naturally generate $\varepsilon_{\Phi 2} \sim \alpha_F^2 \sim 10^{-3}$, but argues that choosing $\mu = \Lambda = 17 M_3$ eliminates $U(3)_F$ EFT radiative corrections because $SU(9)\times U(1)$ forbids $V_{\Phi 2}$ above $\Lambda$. However, setting the tree-level Wilson coefficient $\varepsilon_{\Phi 2}(\Lambda) = 0$ at $\mu = \Lambda = 17 M_3$ leaves large **infrared** logarithms $\ln(M_{ij}^2/\Lambda^2) \le \ln(1/17^2) = -5.666$ inside $V_{\text{CW}}^{\text{gauge}}(\Phi; \Lambda)$:
1. **Spectrum destabilization along $x$:** At $\Phi_0$, $\partial_x V_{\text{CW}}^{\text{gauge}}/\partial_x V_{\Phi 2}$ acts as an effective negative quartic $\varepsilon_{\Phi 2}^{\text{eff,CW}}(x_0; 17M_3) = -5.933\times 10^{-3}$ ($-3.532\times 10^{-3}$ at $\mu = 5M_3$; $-3.737\times 10^{-4}$ even at $\mu = M_3$, zero UV log). This has the **opposite sign** from the $+6.420\times 10^{-3}$ required to fit the lepton spectrum, displacing $x$ by $\delta x = +2.620\times 10^{-3}/\varepsilon_{\Phi 3}$ at $\mu = 17M_3$ (or $+1.650\times 10^{-4}/\varepsilon_{\Phi 3}$ at $\mu = M_3$). Preserving the lepton hierarchy ($|\delta x| \lesssim 3\times 10^{-3}$) without counterterm cancellation forces $\varepsilon_{\Phi 3} \gtrsim 0.9$ at $\mu = 17M_3$ ($\gtrsim 0.06$ at $\mu = M_3$), which combined with Sumino's Koide stability requirement $\varepsilon_{\Phi 3}/\varepsilon_{K1, X1} \lesssim 10^{-3}$ drives $\varepsilon_{K1}, \varepsilon_{X1} \gg 4\pi$.
2. **Coupled $(\Phi, X)$ Koide shift for $\mathcal{O}_3^{(\ell)}$ (`0812.2103` Eqs. (4.22)–(4.26), (6.13)–(6.14)):** Because $V_{\text{CW}}^{\text{gauge}}(\Phi; \mu)$ is $X$-independent and $U(3)\times U(3)$-invariant (preserving the $U(1)_{T^2}\times\mathbb{Z}_2^2$ symmetries of $\Phi_0$), its linear response along the Koide-violating mode $\Phi(\delta_0) = (1+\delta_0)T^0 + (1-\delta_0)(\sqrt{1-x_0^2}T^2 + x_0 T^8)$ coupled to $(\delta X^{02}, \delta X^{08})$ enters Sumino's Eq. (6.13) purely via $\bar\varepsilon_\Phi^{\text{CW}}(\mu) \equiv -\frac{1}{2 v_0^4}\partial_{\delta_0} V_{\text{CW}}^{\text{gauge}}|_{\Phi_0}$, yielding $\Delta_{\text{CW}}(\mathcal{O}_3^{(\ell)}) = (\frac{1}{8\varepsilon_{K1}} + \frac{33 - 15\sqrt{2}\,x_0}{65\,\varepsilon_{X1}})\bar\varepsilon_\Phi^{\text{CW}}$ (confirmed to $< 10^{-5}$ by full 4D Hessian minimization + singular value decomposition of $\Phi X_A^T \Phi X_A^T$):

| Renormalization scale $\mu$ | $\varepsilon_{\Phi 2}^{\text{eff,CW}}(x_0)$ | $\delta x_{\text{CW}}$ | $\bar\varepsilon_\Phi^{\text{CW}}$ | $\Delta_{\text{CW}}(\mathcal{O}_3^{(\ell)}) \simeq -\delta Q/Q$ |
| :--- | :---: | :---: | :---: | :---: |
| $\mu = \Lambda = 17 M_3$ | $-5.933\times 10^{-3}$ | $+2.620\times 10^{-3}/\varepsilon_{\Phi 3}$ | $-1.606\times 10^{-3}$ | $-2.007\times 10^{-4}/\varepsilon_{K1} - 6.581\times 10^{-4}/\varepsilon_{X1}$ |
| $\mu = 5 M_3$ | $-3.532\times 10^{-3}$ | $+1.560\times 10^{-3}/\varepsilon_{\Phi 3}$ | $-9.575\times 10^{-4}$ | $-1.197\times 10^{-4}/\varepsilon_{K1} - 3.925\times 10^{-4}/\varepsilon_{X1}$ |
| $\mu = M_3$ (zero UV log) | $-3.737\times 10^{-4}$ | $+1.650\times 10^{-4}/\varepsilon_{\Phi 3}$ | $-1.052\times 10^{-4}$ | $-1.315\times 10^{-5}/\varepsilon_{K1} - 4.312\times 10^{-5}/\varepsilon_{X1}$ |

Including the dynamical $X$ sector (`V_{X1}` and $\mathcal{O}_3^{(\ell)}$) makes the uncancelled Koide shift $4.28\times$ larger (for $\varepsilon_{X1} = \varepsilon_{K1}$) than a $\Phi$-only estimate. Although UV threshold matching contributions to $(\varepsilon_{\Phi 2}(\Lambda), \varepsilon_{\Phi 3}(\Lambda), \varepsilon_{\Phi X1}(\Lambda))$ and 1-loop scalar contributions from $V_{K1}, V_{X1}$ can cancel these terms in principle, doing so requires percent-to-$10^{-4}$-level fine-tuning between UV matching at $\Lambda$ and IR $U(3)_F$ gauge logarithms, quantitatively refuting Sumino's $\mu = \Lambda$ no-fine-tuning argument.

---

### 5. Quantitative Obstructions in SUSY Inverted-Hierarchy Models (`1203.2028`, `1805.09533`, `1809.00425`)

#### 5.1 Generator Normalization and Itemized Sequential SUSY EFT Running

In `1203.2028` Eqs. (3.15), (4.1), and (4.4), the gauge-boson masses $M_{ij}^2 = g_F^2 v_\Psi^2(z_i^{-2} + z_j^{-2})$ ($M_{ii}^2 = 2 g_F^2 v_\Psi^2 z_i^{-2}$) and four-fermion coefficient $G_{ij}/\sqrt{2} = g_F^2/(2 M_{ij}^2)$ use standard generator normalization $\mathrm{tr}(T^a T^b) = \frac{1}{2}\delta^{ab}$ ($\sum_a (T^a)_{ij}(T^a)_{ji} = \frac{1}{2}$). Substituting $\sum_a (T^a)_{ij}(T^a)_{ji} = \frac{1}{2}$ into `1203.2028` Eqs. (2.1)–(2.2) gives
$$
\delta m_{ei} = 2 m_{ei}\sum_j \frac{-2 g_F^2 (1/2)}{16\pi^2}\ln\frac{\mu}{M_{ij}} = +m_{ei}\frac{\alpha_F^{\text{std}}}{4\pi}\sum_j \ln\frac{M_{ij}^2}{\mu^2},
$$
which is half the $\frac{\alpha_F}{2\pi}$ printed in `1203.2028` Eq. (2.1). Matching to $\rho\zeta = \frac{3\alpha_{\text{em}}}{4\pi}\zeta$ yields $\zeta = \frac{1}{3}\frac{\alpha_F^{\text{std}}}{\alpha_{\text{em}}}$, so the physical coupling in standard normalization at $\zeta = 7/4$ is $\alpha_F^{\text{std}} = 3\zeta\alpha_{\text{eff}} = 0.03876$ ($g_F = 0.6979$).

Under the inverted sequential breaking $SU(3)_F\times U(1)_F \xrightarrow{M_{11}} SU(2)_{23}\times U(1)_{23} \xrightarrow{M_{22}} U(1)_3 \xrightarrow{M_{33}} \emptyset$ ($M_{11}:M_{22}:M_{33} = 58.97:14.38:1$), SUSY 1-loop beta functions $b = -3C_2(G) + \sum_{\text{chiral}} S(R)$ obey the exact matter-independent splittings $b_{U(1)_F} - b_{SU(3)_F} = +9$ and $b_{U(1)_{23}} - b_{SU(2)_{23}} = +6$ for fundamental/antifundamental chiral matter (each contributing $+1/2$ to all three stages). Counting the explicit $U(3)$ representations in `1203.2028` Table 1 ($\ell, e^c$: $3$ fundamentals $\to +1.5$; quarks $Q, u^c, d^c$: $12$ fundamentals $\to +6.0$; minimal surviving $\Psi,\bar\Psi$: $4$ doublets on $[M_{22}, M_{11}] \to +2.0$ and $2$ singlets on $[M_{33}, M_{22}] \to +1.0$; light $\Phi,\bar\Phi \sim (\mathbf{3},\mathbf{3}^*)\oplus(\mathbf{3}^*,\mathbf{3})$: $6$ fundamentals $\to +3.0$), sequential running across $[M_{33}, M_{11}]$ (even with $\Lambda = M_{11}$, zero UV running above $M_{11}$, weighted $\frac{3}{4}\alpha_{SU(2)_{23}} + \frac{1}{4}\alpha_{U(1)_{23}}$ on $[M_{22}, M_{11}]$ and $\alpha_{U(1)_3}$ on $[M_{33}, M_{22}]$) shifts $\Delta\ln Q$ relative to constant $\alpha_F$ ($\zeta = 7/4$) by:

| Itemized SUSY $U(3)_F$ light matter ($\Lambda = M_{11}$) | $(b_{SU(2)_{23}}, b_{U(1)_{23}}, b_{U(1)_3})$ | $\Delta\ln Q_{\text{run}} - \Delta\ln Q_{\text{const}}$ | Shift [$\sigma_{\text{exp}}$] |
| :--- | :---: | :---: | :---: |
| Leptons only ($n_F = 3$, no light flavons) | $(-4.5, +1.5, +1.5)$ | $-3.556\times 10^{-5}$ | $-4.7\sigma$ |
| Leptons + minimal surviving $\Psi, \bar\Psi$ | $(-2.5, +3.5, +2.5)$ | $+2.064\times 10^{-5}$ | $+2.7\sigma$ |
| Quarks + leptons ($n_F = 15$, no light flavons) | $(+1.5, +7.5, +7.5)$ | $+1.360\times 10^{-4}$ | $+17.8\sigma$ |
| Quarks + leptons + minimal $\Psi, \bar\Psi$ (`1203.2028` Sec. 4) | $(+3.5, +9.5, +8.5)$ | $+1.811\times 10^{-4}$ | $+23.8\sigma$ |
| Quarks + leptons + minimal $\Psi, \bar\Psi$ + light $\Phi, \bar\Phi$ | $(+6.5, +12.5, +11.5)$ | $+2.494\times 10^{-4}$ | $+32.7\sigma$ |

#### 5.2 Universal Two-Loop MSSM $\tan\beta$ Bound

Integrating 2-loop MSSM RGEs (Martin–Vaughn 1994) from `AHS25` Table 4 $\overline{\text{DR}}$ inputs at $M_{\text{SUSY}} = 3\text{ TeV}$ up to $\Lambda$ (matching `AHS25` Table 5 at $M_{\text{GUT}} = 2\times 10^{16}\text{ GeV}$ to $1.56\%$ at $\tan\beta=10$ and $0.39\text{--}0.40\%$ at $\tan\beta = 30, 50$) shows that $\beta_{y_\tau}^{\text{MSSM}} - \beta_{y_\mu}^{\text{MSSM}} \simeq \frac{3 y_\tau^2}{16\pi^2} \propto 1 + \tan^2\beta$ drives $Q(\Lambda)$ monotonically upward—the same sign as QED:

| Family scale $\Lambda$ [GeV] | $\tan\beta_{\max}(2\sigma)$ | $\Delta\ln Q_{\text{MSSM}}$ ($\tan\beta = 5$) | $\Delta\ln Q_{\text{MSSM}}$ ($\tan\beta = 10$) | $\Delta\ln Q_{\text{MSSM}}$ ($\tan\beta = 30$) |
| :---: | :---: | :---: | :---: | :---: |
| $10^5$ | $3.78$ | $+2.597\times 10^{-5}$ ($+3.4\sigma$) | $+1.010\times 10^{-4}$ ($+13.2\sigma$) | $+9.115\times 10^{-4}$ ($+119.6\sigma$) |
| $10^6$ | $2.90$ | $+4.204\times 10^{-5}$ ($+5.5\sigma$) | $+1.636\times 10^{-4}$ ($+21.5\sigma$) | $+1.491\times 10^{-3}$ ($+195.6\sigma$) |
| $10^8$ | $2.13$ | $+7.192\times 10^{-5}$ ($+9.4\sigma$) | $+2.803\times 10^{-4}$ ($+36.8\sigma$) | $+2.598\times 10^{-3}$ ($+340.9\sigma$) |
| $10^{10}$ | $1.74$ | $+9.891\times 10^{-5}$ ($+13.0\sigma$) | $+3.861\times 10^{-4}$ ($+50.7\sigma$) | $+3.632\times 10^{-3}$ ($+476.5\sigma$) |
| $10^{12}$ | $1.49$ | $+1.232\times 10^{-4}$ ($+16.2\sigma$) | $+4.812\times 10^{-4}$ ($+63.1\sigma$) | $+4.587\times 10^{-3}$ ($+601.8\sigma$) |
| $2\times 10^{16}$ | $1.18$ | $+1.666\times 10^{-4}$ ($+21.9\sigma$) | $+6.522\times 10^{-4}$ ($+85.6\sigma$) | $+6.360\times 10^{-3}$ ($+834.5\sigma$) |

#### 5.3 Incompatibility of $Q(\Lambda) = 2/3$ and $\kappa(\Lambda) = 1/486$ (`arXiv:1805.09533`) & Belle II 2024 Bound

In `1203.2028` Eqs. (2.6)–(2.7), the off-diagonal family gauge bosons shift the high-scale mass ratios according to
$$
\ln\frac{m_i(\Lambda)}{m_3(\Lambda)} = \ln\frac{m_i^{\text{pole}}}{m_3^{\text{pole}}} + \Delta_{\text{QED+HVP}}\ln\frac{m_i}{m_3} + \rho_{\text{eff}}\,\zeta\, F_{i3},
$$
with $F_{13} = \frac{1}{2}\ln\frac{m_\tau^2}{m_e^2} + \frac{1}{2}\ln\frac{m_\mu^2}{m_e^2} + \ln\frac{1+m_e/m_\mu}{1+m_\mu/m_\tau}$ and $F_{23} = \frac{1}{2}\ln\frac{m_\tau^2}{m_\mu^2} + \ln\frac{1+m_e/m_\mu}{1+m_e/m_\tau}$. Solving $Q(\Lambda) = 2/3$ with our dispersive QED+HVP ratios gives $\zeta_*^{(Q)} = 1.74773$, at which $m_e(\Lambda)/m_\tau(\Lambda)$ is shifted upward by $+1.286\%$. Because $\kappa \propto \sqrt{m_e}$ is linearly sensitive to $\sqrt{m_e}$ (whereas $Q$ has $|w_e| = 0.0132$), this drives $\kappa(\Lambda) = 0.00207537$ ($+0.8631\%, +247.1\sigma$ above $1/486$)—$3.16\times$ worse than $\kappa^{\text{pole}} = 0.00206323$ ($+0.2731\%, +78.2\sigma$). Conversely, solving $\kappa(\Lambda) = 1/486$ requires $\zeta_*^{(\kappa)} = 1.05505$, which breaks $Q(\Lambda) = 2/3$ by $+6.905\times 10^{-4}$ ($+90.6\sigma$). Including MSSM $\tan\beta$ running pushes $\zeta_*^{(Q)}$ higher and worsens the $\kappa$ tension further. Finally, Belle II 2024 (`arXiv:2405.14625`) measures $|g_\mu/g_e|_\tau = 0.9974 \pm 0.0019$ ($-1.37\sigma$ below unity); constraining Koide–Yamashita's strictly positive prediction $\Delta R_\tau = \epsilon_\mu = \frac{1}{4}z_2^2(v_W/v_\Psi)^2 > 0$ via a physical-boundary 95% CL upper limit gives $\epsilon_\mu < 2.395\times 10^{-3}$, i.e., $v_\Psi > 0.60\text{ TeV}$ ($M_{33} > 0.61\text{ TeV}$), while eliminating the $+1\sigma$ positive excess that motivated `1203.2028`.

## Verification

All analytical identities, numerical evaluations, linear-programming positivity bounds, differential-equation integrations, matrix singular value decompositions, and `#11212` cross-checks are independently verified by [`verify.py`](file:///workspace/submission/PC-000163/verify.py) (Python 3 with `numpy` and `scipy` only, zero network or file I/O, `warnings.simplefilter("error")`, runtime `3.05 s`, exit code `0`). Specifically, `verify.py` certifies:

1. **Module 1 (PDG 2024/2026 Baseline):** Reproduces $Q^{\text{pole}} = 0.6666644634 \pm 0.0000050810$ ($-0.43\sigma$; PDG 2026 $m_e$ shift $-1.19\times 10^{-11}$), $m_\tau^{\text{Koide}} = 1776.96903\text{ MeV}$, $w_i$, the $14.20\% / 85.80\%$ two-interval decomposition, and $\kappa^{\text{pole}} = 0.0020632328$ ($+78.2\sigma$).
2. **Module 2 (Dispersive HVP, Positivity LP, `#11212` Dissection & SM RGE):**
   - Verifies 64-point Gauss–Legendre `K_raw` against `scipy.integrate.quad` to $< 10^{-12}$, strict positivity $K_{\text{mass}}(s; M_a, M_b) > 0$ on 200 points in $[10^{-8}, 10^6]\text{ GeV}^2$, and `K_g2` normalization against the KNT19 Table 1 pQCD row (`0.481` vs `0.48`, `2.055` vs `2.07`, `5.298` vs `5.33`).
   - Verifies 2-loop leptonic dispersion integrals against Bekavac/Marquard/Martin analytical formulas to $< 10^{-11}$ (`-3.28e-12`, `-8.65e-12`, `+5.40e-12`).
   - Certifies the row-normalized positivity LP upper/lower bounds on a 5,000-point grid with zero violations and verified subset monotonicity ($[2m_\pi, 11.199] \subset [m_{\pi^0}, 11.199]$), computes the pQCD tail and BMW lattice stress test ($+0.010\sigma$), reproduces `#11212` (`0.6678202284`) to 10 digits and certifies the 4-term additive decomposition of the $+6.114\times 10^{-6}$ gap, compares against Arason (`+19.53 sigma`), `AHS25` (`+0.51 sigma`), and `HZ20` (`+0.28 sigma`), and integrates 2-loop SM RGEs to $M_{\text{Pl}}$ (confirming PDG 2024 $K^{-1}(d,s,b) = 2/3$ crossing at $263.80\text{ TeV}$).
3. **Module 3 (Sumino Sequential EFT & Unification):** Verifies $\mathrm{tr}(T^a T^b) = \frac{1}{2}\delta^{ab}$, $9\times 9$ mass-matrix diagonalization vs. sequential EFT matching ($10^{-14}$ at $g_0 = g_3$; $\le 0.30\%$ for $g_0/g_3 \in [0.85, 1.15]$), matter-independent beta splittings $+11$ and $+22/3$, central and $\pm 2\sigma$ unification scales across 8 matter/cutoff scenarios, and the $21.61\times$ ($u\bar u$) / $16.76\times$ ($d\bar d$) partonic $\sigma\cdot\mathrm{BR}(e^+e^-)$ ratio of $A_1^1$ vs. $Z'_{\text{SSM}}$.
4. **Module 4 (True-Vacuum `0812.2103` CW Audit):** Verifies $x_0$, $U_0^T U_0$ swapping $v_1 \leftrightarrow v_3$, $V_{\Phi 3}(\Phi(v)) = 2v_1^2 v_3^2 + v_2^4$, $u_\perp\cdot\nabla_v V_{\Phi 3} = +0.06269$ and $u_\perp\cdot\nabla_v V_{\Phi X1} = -0.93697$ (proving withdrawal of the counterterm-independent bound), the positive sign $\varepsilon_{\Phi 2}/\varepsilon_{\Phi 3} = +6.420\times 10^{-3}$ (correcting `0812.2103`'s $-6\times 10^{-3}$), the unitary-invariant 9-boson mass spectrum at $\Phi_0$ and identity $\mathrm{Tr}(M_F^4) = \frac{g_F^4}{4}(6V_{\Phi 2} + 2[\mathrm{tr}\Phi^\dagger\Phi]^2)$ to $10^{-14}$, the 1-loop gauge beta function $+\frac{9}{4}\alpha_F^2$, Sumino's `0812.2103` Eqs. (4.26) & (6.13) via $X_A$ and 4D Hessian + SVD minimization to $< 10^{-5}$, and $\varepsilon_{\Phi 2}^{\text{eff,CW}}(x_0)$, $\delta x_{\text{CW}}$, and $\Delta_{\text{CW}}(\mathcal{O}_3^{(\ell)})$ at $\mu = 17M_3, 5M_3, M_3$.
5. **Module 5 (Koide–Yamashita SUSY Obstructions):** Verifies itemized Table 1 sequential SUSY EFT shifts ($-4.7\sigma$ to $+32.7\sigma$), 2-loop MSSM RGE cross-checks against `AHS25` Table 5 ($0.39\text{--}1.56\%$), $\tan\beta_{\max}(\Lambda)$ from $10^5\text{ GeV}$ to $2\times 10^{16}\text{ GeV}$, the $Q$–$\kappa$ incompatibility ($+247.1\sigma$ at $\zeta_*^{(Q)}$; $+90.6\sigma$ at $\zeta_*^{(\kappa)}$), and the Belle II 2024 95% CL bound $v_\Psi > 0.60\text{ TeV}$.

### Explicit Approximations & Uncertainties
- **QED/HVP sector:** The $\mathcal{O}(\alpha^3)$ hadronic-lepton VP-chain cross-term ($+6.04\times 10^{-7}$ in $\ln(\bar m_\tau/\bar m_\mu)$) uses a smooth $\Delta\alpha_{\text{had}}(q^2)$ profile; varying it by $\pm 20\%$ shifts $\ln Q$ by $\pm 1.8\times 10^{-8}$. Combined with the positivity LP half-width ($\pm 6.6\times 10^{-8}$), KNT19 $L_1$ error ($\pm 2.5\times 10^{-8}$), and 1-loop EW flavor-breaking bound ($< 1.88\times 10^{-7}$), the total theoretical uncertainty is $|\Delta Q_{\text{th}}| \lesssim 1.4\times 10^{-7}$.
- **Sumino & Koide–Yamashita gauge sectors:** Sequential EFT running is evaluated at 1-loop with step-function matching at $M_k$; 9-boson diagonalization confirms 1-loop finite threshold remainders are $\le 0.3\%$ at $\alpha_3/\alpha_0 = 1.155$, well below the $\pm 2\sigma$ PDG unification band.
- **Sumino CW analysis:** Evaluates the 1-loop $U(3)_F$ gauge potential in Landau gauge; scalar loops from $V_{K1}, V_{X1}$ and UV matching at $\Lambda$ are not included and can in principle fine-tune against the gauge CW shift.
- **MSSM running:** Evaluated at 2-loop in $\overline{\text{DR}}$ from a single degenerate threshold $M_{\text{SUSY}} = 3\text{ TeV}$ with zero $\tan\beta$-enhanced SUSY threshold corrections ($\eta_\ell = \eta_\tau = 0$).

## Sources

All sources listed below were directly opened and verified from their primary source files:

1. Y. Sumino, *Family Gauge Symmetry and Koide's Mass Formula*, Phys. Lett. B 671 (2009) 477, `arXiv:0812.2090`, <https://arxiv.org/abs/0812.2090>
2. Y. Sumino, *Family Gauge Symmetry as an Origin of Koide's Mass Formula and Charged Lepton Spectrum*, JHEP 05 (2009) 075, `arXiv:0812.2103`, <https://arxiv.org/abs/0812.2103>
3. Y. Koide, *What Physics Does The Charged Lepton Mass Relation Tell Us?*, FLASY 2018, `arXiv:1809.00425`, <https://arxiv.org/abs/1809.00425>
4. A. Rivero, *New sum rules of the Koide type*, Phys. Lett. B (2026), `arXiv:2606.10060`, <https://arxiv.org/abs/2606.10060>
5. Physics Commons Issue `#11212` (accepted 2026-12-28), *Partial result — pole vs MSbar running & PDG 2026 $K^{-1}(d,s,b)$, Sumino $U(3)_F$ anomalies, cone/LEE proofs, potential no-go theorems, duality, and PDF audit*, <https://github.com/OpenRSI-Foundation/physics-commons/issues/11212>
6. Y. Koide, Y. Sumino, and M. Yamanaka, *Tests of a Family Gauge Symmetry Model at $10^3$ TeV Scale*, Phys. Lett. B 695 (2011) 279, `arXiv:1007.4739`, <https://arxiv.org/abs/1007.4739>
7. Y. Koide and T. Yamashita, *Family Gauge Bosons with an Inverted Mass Hierarchy*, Phys. Lett. B 711 (2012) 384, `arXiv:1203.2028`, <https://arxiv.org/abs/1203.2028>
8. Y. Koide and T. Yamashita, *Charged Lepton Mass Relations in a SUSY Scenario*, Phys. Lett. B 787 (2018) 171, `arXiv:1805.09533`, <https://arxiv.org/abs/1805.09533>
9. Y. Koide, *Sumino Model and My Personal View*, `arXiv:1701.01921`, <https://arxiv.org/abs/1701.01921>
10. A. Strumia, *A Texture of Leptons for the Koide and Alikhanov relations*, `arXiv:2610.10696`, <https://arxiv.org/abs/2610.10696>
11. N. Li and B.-Q. Ma, *Energy scale independence of Koide's relation for quark and lepton masses*, Phys. Rev. D 73 (2006) 013009, `hep-ph/0601031`, <https://arxiv.org/abs/hep-ph/0601031>
12. Z.-z. Xing and H. Zhang, *On the Koide-like Relations for the Running Masses of Charged Leptons, Neutrinos and Quarks*, Phys. Lett. B 635 (2006) 107, `hep-ph/0602134`, <https://arxiv.org/abs/hep-ph/0602134>
13. S. Antusch, K. Hinze, and S. Saad, *Updated Running Quark and Lepton Parameters at Various Scales*, `arXiv:2510.01312`, <https://arxiv.org/abs/2510.01312>
14. G.-y. Huang and S. Zhou, *Precise Values of Running Quark and Lepton Masses in the Standard Model*, Phys. Rev. D 103 (2021) 016010, `arXiv:2009.04851`, <https://arxiv.org/abs/2009.04851>
15. S. P. Martin and D. G. Robertson, *Standard Model parameters in the tadpole-free pure $\overline{\text{MS}}$ scheme*, Phys. Rev. D 100 (2019) 073004, `arXiv:1907.02500`, <https://arxiv.org/abs/1907.02500>
16. S. P. Martin, *Matching relations for decoupling in the Standard Model at two loops and beyond*, Phys. Rev. D 99 (2019) 033007, `arXiv:1812.04100`, <https://arxiv.org/abs/1812.04100>
17. S. Bekavac, A. Grozin, D. Seidel, and M. Steinhauser, *Light quark mass effects in the on-shell renormalization constants*, JHEP 10 (2007) 006, `arXiv:0708.1729`, <https://arxiv.org/abs/0708.1729>
18. P. Marquard, A. V. Smirnov, V. A. Smirnov, M. Steinhauser, and D. Wellmann, *$\overline{\text{MS}}$-on-shell quark mass relation up to four loops in QCD and a general $SU(N)$ gauge group*, Phys. Rev. D 94 (2016) 074025, `arXiv:1606.06754`, <https://arxiv.org/abs/1606.06754>
19. A. Keshavarzi, D. Nomura, and T. Teubner, *The $g-2$ of charged leptons, $\alpha(M_Z^2)$ and the hyperfine splitting of muonium*, Phys. Rev. D 101 (2020) 014029, `arXiv:1911.00367`, <https://arxiv.org/abs/1911.00367>
20. ATLAS Collaboration, *Search for high-mass dilepton resonances using 139 fb$^{-1}$ of $pp$ collision data collected at $\sqrt{s}=13$ TeV with the ATLAS detector*, Phys. Lett. B 796 (2019) 68, `arXiv:1903.06248`, <https://arxiv.org/abs/1903.06248>
21. Belle II Collaboration, *Test of light-lepton universality in $\tau$ decays with the Belle II experiment*, JHEP 08 (2024) 205, `arXiv:2405.14625`, <https://arxiv.org/abs/2405.14625>
22. Wikipedia, *Koide formula* (accessed 2026-12-29), <https://en.wikipedia.org/wiki/Koide_formula>

## Comparison with known results

- **Earlier accepted Physics Commons submission [`#11212`](https://github.com/OpenRSI-Foundation/physics-commons/issues/11212) (accepted 2026-12-28):**
  - *What `#11212` already established (full credit):* Certified PDG 2026 pole-mass evaluation ($Q^{\text{pole}} = 0.6666644634 \pm 5.081\times 10^{-6}$, $-0.434\sigma$; $\kappa^{\text{pole}} = 0.00206323$, $+77.97\sigma$); identification of the fixed-$\alpha(M_Z)$ linearized Arason bias in Koide (`1809.00425` Eq. (1.1), $1.00189 \pm 0.00002$) and Xing–Zhang (`hep-ph/0602134` Eq. (9), $0.66792$) relative to 2-loop running QED (`CALC-03`); coupled SM running of $Q$ to $M_{\text{Pl}}$ and PDG 2026 collapse of Rivero's $K^{-1}(d,s,b)$ crossing from $344.37\text{ TeV}$ to $993.98\text{ GeV}$; Sumino $(3,\bar 3)$ LR cancellation, 9-channel anomaly table, constant-coupling $\frac{1}{4}\alpha_W(\mu) = \alpha_{\text{em}}(m_\tau)$ crossing ($352.72\text{ TeV}$), and $K_L\to e\mu$ bound; Haar/simplex/log-uniform look-elsewhere proofs; $O(1)\times O(5)$, degree-4, Haba–Koide, and real-$A_4$ flavon-potential no-go theorems; self-dual duality and neutrino Koide bounds; and a printed-PDF literature audit.
  - *Why our $Q_{\overline{\text{MS}}}(M_Z) = 0.66782634 \pm 1.4\times 10^{-7}$ differs from `#11212`'s $0.66782023$ by $+6.114\times 10^{-6}$ ($+1.203\sigma$):* As dissected quantitatively in Derivation Sec. 2.4 and verified in `verify.py`, `#11212` placed an on-shell $-5/6$ subtraction inside $\overline{\text{MS}}$ $\alpha^{-1}(\mu < 1\text{ GeV})$ ($-2.091\times 10^{-6}$), combined hadronic-shifted $\alpha(m_\tau)$ in 1-loop $\tau$ matching with lepton-only `n_light["tau"] = 2` at 2-loop and discontinuous $\alpha$ resets at $0.30, 0.50\text{ GeV}$ (giving a wrong-sign $-1.526\times 10^{-6}$ net hadronic artifact instead of the strictly positive $+2.397\times 10^{-6}$ dispersive HVP shift), and omitted heavy-lepton decoupling, Bekavac finite-mass functions, and 3-loop pure-lepton resummation ($-1.003\times 10^{-7}$).
  - *Novelty strictly beyond `#11212`:* (1) The UV-finite 2-loop dispersive VP theorem ($K_{\text{mass}} > 0$) and certified KNT19 optical-theorem positivity sandwich bounds fixing $Q_{\overline{\text{MS}}}(M_Z) = 0.66782634 \pm 1.4\times 10^{-7}$ and $(\bar\alpha_{\text{eff}}^{\text{QED}})^{-1} = 135.450$; (2) sequential $U(3)_F \to U(2)_{12} \to U(1)_1$ EFT running, the matter-independent Yang–Mills splitting theorem ($+11, +22/3$), and ATLAS Run 2 $ee$-channel recasting ($21.6\times$/$16.8\times$ vs. $Z'_{\text{SSM}}$) for Sumino's model; (3) the true-vacuum $(\Phi_0, X_0)$ 1-loop gauge Coleman–Weinberg naturalness obstruction against `0812.2103` Sec. 5's $\mu = \Lambda$ argument, plus the sign-typo correction $\varepsilon_{\Phi 2}/\varepsilon_{\Phi 3} = +6.42\times 10^{-3}$; and (4) all four quantitative Koide–Yamashita SUSY obstructions (factor-of-2 generator normalization & itemized Table 1 sequential SUSY EFT running, universal 2-loop MSSM $\tan\beta_{\max}(\Lambda)$ bounds, $Q(\Lambda)=2/3$ vs. $\kappa(\Lambda)=1/486$ incompatibility, and the Belle II 2024 $\tau$-universality bound).
- **Versus individual published Koide/Sumino papers (paper-by-paper audit of fixed-$\alpha(M_Z)$ usage):**
  - *Direct fixed-$\alpha(M_Z)$ 1-loop Arason evaluations:* **Xing & Zhang (`hep-ph/0602134`)** directly evaluate Eqs. (5)–(6) with fixed $\alpha(M_Z) = 1/128.89$ to obtain $Q_\ell(M_Z) = 0.66792$; **Koide & Yamashita (`1203.2028`)** directly evaluate $R = K(m_{ei})/K(m_{ei}^0)$ with fixed $\alpha(m_Z) = 1/127.916$ in Sec. 2 (finding $\zeta = 1.752 \approx 7/4$); **Koide (`1809.00425`)** prints $K(m_{ei}^{\text{run}}) = \frac{2}{3}(1.00189 \pm 0.00002)$ at $\mu = m_Z$ alongside the linearized fixed-$\alpha(\mu)$ Eq. (3.1) (already flagged by `#11212`).
  - *Inherited inputs or quoted figures (not fresh fixed-$\alpha(M_Z)$ evaluations):* **Li & Ma (`hep-ph/0601031`)** take $m_\ell(M_Z)$ from Fusaoka & Koide (1998, Phys. Rev. D 57, 3986) to get $k_\ell(91\text{ GeV}) = 1.001881$; **Koide, Sumino & Yamanaka (`1007.4739`)** quote $K(m_Z) = \frac{2}{3}(1.00189 \pm 0.00002)$ in Sec. 1; **Koide & Yamashita (`1805.09533`)** and **Koide (`1701.01921`)** write the Arason 1-loop form without printing a numerical $Q(M_Z)$; **Sumino (`0812.2090`, `0812.2103`)** does **not** use fixed $\alpha(M_Z)$—he cites Li & Ma and Xing & Zhang for the $\approx 0.1\%$ shift in $Q^{-1/2}$ and explicitly identifies $\alpha(m_\tau)$ as the relevant QED scale; **Strumia (`2610.10696`, *"A Texture of Leptons for the Koide and Alikhanov relations"*)** does **not** evaluate $Q(M_Z)$ with the fixed-$\alpha(M_Z)$ formula, merely quoting *"a relative deviation of about $0.2\%$ at the electroweak scale"* from Xing & Zhang (`hep-ph/0602134`).
  - Replacing the fixed-$\alpha(M_Z)$ Arason estimate with our dispersive QED+HVP calculation yields the two-interval effective couplings $\bar\alpha_{e\mu}^{-1} = 136.578$ and $\bar\alpha_{\mu\tau}^{-1} = 135.266$ ($(\bar\alpha_{\text{eff}}^{\text{QED}})^{-1} = 135.450$), shifting $(Q(M_Z)-Q^{\text{pole}})/Q^{\text{pole}}$ from $+1.892\times 10^{-3}$ to $+1.74282\times 10^{-3}$ ($-19.53\sigma$, refining `#11212`'s running-QED correction by $+1.20\sigma$ via proper $\overline{\text{MS}}$ running and dispersive HVP).
- **Versus `SMDR` (`1907.02500`), Huang & Zhou (`2009.04851`), Antusch, Hinze & Saad (`2510.01312`), and Rivero (`2606.10060`):** `SMDR`-based tables stop RG running at $Q = m_c$ and treat $u,d,s$ as massless perturbative quarks below $m_c$, inducing a $+3.85\times 10^{-6}$ ($+0.51\sigma$, $\Delta Q = +2.57\times 10^{-6}$) upward bias in `AHS25` Eq. (2.4) and $+2.16\times 10^{-6}$ ($+0.28\sigma$) in `HZ20` Table 3 (plus a $0.09\%$ low-scale truncation error on $m_e(M_Z)$). Our certified positivity-sandwich dispersive evaluation reduces the theoretical uncertainty on $Q_{\overline{\text{MS}}}(M_Z)$ to $\pm 1.4\times 10^{-7}$—over an order of magnitude tighter than `SMDR`/`HZ20` and $\sim 36\times$ below the PDG experimental error.
- **Versus Sumino (`0812.2090`, `0812.2103`) and Koide–Sumino–Yamanaka (`1007.4739`):** We quantitatively resolve two issues explicitly left open in `0812.2103`: (i) sequential EFT running with exact $+11, +22/3$ Yang–Mills splitting pushes quark+lepton $SU(2)_L \times U(3)_F$ unification at $\Lambda = 17 M_3$ to $M_{11} = 1.90\text{ TeV}$ ($0.02\text{ TeV}$ with mirror anomaly-cancelling fermions at $M_3$), ruled out by ATLAS Run 2 $ee$ searches and $K^+\to\pi^+e^-\mu^+$; and (ii) at the true non-real-diagonal vacuum $(\Phi_0, X_0)$, 1-loop $U(3)_F$ gauge CW logarithms at $\mu = \Lambda = 17M_3$ induce $\varepsilon_{\Phi 2}^{\text{eff,CW}}(x_0) = -5.933\times 10^{-3}$ (wrong sign vs. $+6.420\times 10^{-3}$) and $\Delta_{\text{CW}}(\mathcal{O}_3^{(\ell)}) = -2.007\times 10^{-4}/\varepsilon_{K1} - 6.581\times 10^{-4}/\varepsilon_{X1}$, refuting `0812.2103` Sec. 5's claim that choosing $\mu = \Lambda$ avoids fine-tuning (while explicitly noting counterterm cancellation remains algebraically possible).
- **Versus Koide–Yamashita (`1203.2028`, `1805.09533`) and Koide (`1809.00425`):** Neither paper computed the factor-of-2 standard-normalization coupling and sequential SUSY $U(3)_F$ gauge running ($-4.7\sigma$ to $+32.7\sigma$ across itemized Table 1 spectra even at $\Lambda = M_{11}$), the constructive 2-loop MSSM $\tan\beta$ running bound ($\tan\beta \le 3.78$ at $10^5\text{ GeV}$ down to $1.18$ at $M_{\text{GUT}}$), the Belle II 2024 $\tau$-universality update ($v_\Psi > 0.60\text{ TeV}$), nor the effect of the uncompensated $+1.286\%$ electron shift on $\kappa = 1/486$ (`1805.09533`), which worsens $\kappa(\Lambda)$ from $+78.2\sigma$ to $+247.1\sigma$ ($3.16\times$ worse).
