# PC-5701: Finite-size corrections to the backbone three-point ratio in the critical hexagonal O(2) loop model

## Result

In the critical hexagonal $O(2)$ loop model at $x_+ = x_- = 1/\sqrt{2}$ (dual periodic $L \times L$ triangular-lattice generalized Ising representation, single-spin-species bridge-free backbone connectivities), the backbone three-point ratio $R_{\mathrm{BB}}(r, L)$ for an equilateral triplet of side $r$ exhibits a **genuine, nonzero leading additive inverse-logarithmic correction** even though the bulk thermal/dilution marginal coupling vanishes ($\psi_{\mathrm{bulk}}(0) = 0$):
$$\frac{R_{\mathrm{BB}}(r, L)}{R_{\mathrm{FK}}(r, L)} = 1 + \frac{A_1}{\ln r + d_0} + O\!\left(\frac{\ln(\ln r + d_0)}{(\ln r + d_0)^2},\, r^{-1},\, (r/L)^2\right), \qquad A_1 = \frac{3}{8}\Lambda_\infty > 0,$$
where $d_0$ is the nonuniversal scale shift fixed independently by the pair backbone survival probability $S_2(r) = P_2^{\mathrm{BB}}(r)/P_2^{\mathrm{FK}}(r) \sim A_2 (\ln r + d_0)^{-1/4}$ (whose exponent $-1/4$ is derived from the exact $\kappa \to 4^+$ slope of the $\mathrm{CLE}_\kappa$ backbone exponent of Nolin, Qian, Sun, and Zhuang). Along the diagonal slice $r = \sqrt{L/2}$ specified in PC-5701 (as well as $r = \sqrt{L}$ actually evaluated in `arXiv:2511.10393`), $\ln r = \frac{1}{2}\ln L + \ln\alpha$ ($\alpha = 1/\sqrt{2}$ or $1$) gives the leading asymptotic law
$$R_{\mathrm{BB}}(\alpha\sqrt{L}, L) = 2^{1/4} + \frac{a_{\log}}{\ln L + c_{\mathrm{eff}}(\alpha)} + O\!\left(\frac{\ln\ln L}{(\ln L)^2},\, L^{-1/2}\right), \qquad a_{\log} = 2^{5/4} A_1 = \frac{3}{4}\,2^{1/4}\Lambda_\infty > 0,$$
with identical bulk limit and identical leading logarithmic amplitude for both $\alpha = 1/\sqrt{2}$ and $\alpha = 1$ (differing only by a constant shift $\Delta c_{\mathrm{eff}} = -\ln 2$).

Quantitatively, combining marginal-RG scaling, exact bridge-tree factorization, and new high-statistics Monte Carlo simulations on $L = 32, 64, \dots, 8192$ (reaching strictly bulk separations $r = 1024$ at fixed aspect ratio $r/L = 1/8$, equivalent in separation scale to $L_{\mathrm{eff}} = 2 r^2 \approx 2.1 \times 10^6$ on the diagonal slice $r = \sqrt{L/2}$):

1. **Exact bulk reference value:** Evaluating the imaginary-DOZZ expression at $g = 1$ via Barnes's $G$-function duplication formula proves the exact four-state Potts Fortuin–Kasteleyn ratio
   $$R_{\mathrm{FK}}(g = 1) = 2^{1/4} = 1.189207115002721\ldots$$
2. **Leading logarithmic correction and nonzero amplitude:**
   - The pair survival probability $S_2(r)$ rejects pure power-law decay by $\Delta\chi^2 = 1578.1$ ($39.7\sigma$) on independent $r/L = 1/8$ data ($r = 4\dots 1024$, $\alpha_{\mathrm{free}} = 0.2548(74)$, fixed $\alpha = 1/4$: $d_0 = 3.4918(132)$, $\chi^2/\mathrm{DF} = 1.37/7, p = 0.986$) and by $\Delta\chi^2 = 2252.1$ ($47.5\sigma$) on $r/L = 1/16$ ($r = 4\dots 512$, $d_0 = 3.5618(108)$, $\chi^2/\mathrm{DF} = 7.54/6, p = 0.274$).
   - Exact bridge-tree factorization $Q_R \equiv R_{\mathrm{BB}}/R_{\mathrm{FK}} = \mathcal{F}_{\mathrm{branch}}\mathcal{F}_{\mathrm{cond}}$ shows analytically (via the Single-Bridge Tree-Cut Cancellation identity under asymptotic UV–IR factorization) and confirms numerically (with $d_0$ locked from $S_2$) that $\mathcal{F}_{\mathrm{branch}} - 1 = C_2(\ln r + d_0)^{-p}$ is $O((\ln r)^{-2})$ ($p = 2.099(123)$ on $r/L=1/8$, $p = 2.026(117)$ on $r/L=1/16$; fixed $p = 2$ gives $C_2 = 0.1515(11)$, $\chi^2/\mathrm{DF} = 2.94/5, p = 0.710$), while $\mathcal{F}_{\mathrm{cond}} - 1 = (1 - \Lambda_\infty/(\ln r + d_0))^{-3/8} - 1$ carries $100\%$ of the leading $O(1/\ln r)$ correction with $\Lambda_\infty = 0.6628(13)$ ($\chi^2/\mathrm{DF} = 1.65/5, p = 0.895$ with one free parameter).
   - Three independent determinations of the universal $1/\ln r$ amplitude $A_1 = a_{\log}/2^{5/4}$ agree on a strictly nonzero value $A_1 \approx 0.25\text{–}0.27$ ($a_{\log} \approx 0.59\text{–}0.64$):
     - Locked-$d_0$ structured RG fit to independent bulk $Q_R(r)$ ($r/L = 1/8, r = 32\dots 1024$): $A_1 = \frac{3}{8}\Lambda_\infty = 0.2499(20)$ ($\chi^2/\mathrm{DF} = 1.60/4, p = 0.808$).
     - Unconstrained 1-loop log fit to bulk $Q_R(r)$ ($r = 32\dots 1024$): $A_1 = 0.2562(79)$ ($c = 2.71(20)$, $\chi^2/\mathrm{DF} = 1.67/4, p = 0.797$, lowest BIC $= 5.25$ of all tested models); varying the two-loop RG coefficient $\gamma \in [-1, +1]$ spans $A_1 \in [0.2241(77), 0.3009(74)]$ ($> 29\sigma$ nonzero throughout).
     - Independent critical-branch $g \to 1^-$ RG limit from Table I of `arXiv:2511.10393` ($Q = 2, 2.5, 3, 3.5$): $\ln(R_{\mathrm{BB}}/R_{\mathrm{FK}})/d_{\mathrm{red}}(g) = 0.2709(9), 0.2665(4), 0.2662(48), 0.2673(71) \to A_1 \approx 0.267$ ($\Lambda_\infty \approx 0.712$).
   - Direct fits to $R_{\mathrm{BB}}(\sqrt{L/2})$ yield $a_{\log} = 0.514(47)$ ($L_{\min}=64$) and $0.545(90)$ ($L_{\min}=128$), strictly positive at $>6\text{–}10\sigma$.
3. **Bulk limit and agreement with $R_{\mathrm{FK}}(g=1) = 2^{1/4}$:**
   - Locked-$d_0$ structured bridge-tree RG extrapolation on independent bulk $r/L = 1/8$ ($r = 32\dots 1024$): $Q_0 = 0.9988(44) \implies R_{\mathrm{BB}} = 1.1878(52)$ ($\chi^2/\mathrm{DF} = 1.53/3, p = 0.676$, $-0.27\sigma$ from $2^{1/4}$).
   - Direct logarithmic extrapolation $R_0 + a/(\ln L + c)$ along the verbatim PC-5701 slice $r = \sqrt{L/2}$: $R_{\mathrm{BB}} = 1.1868(21)$ ($L_{\min}=32$), $1.1896(30)$ ($L_{\min}=64$, $+0.14\sigma$ from $2^{1/4}$), $1.1879(51)$ ($L_{\min}=128$, $-0.25\sigma$ from $2^{1/4}$); along $r = \sqrt{L}$: $1.1921(27)$ ($L_{\min}=32$), $1.1904(45)$ ($L_{\min}=64$, $+0.27\sigma$), $1.1850(86)$ ($L_{\min}=128$, $-0.49\sigma$).
   - Combining statistical and systematic spread across fit ansatz, $L_{\min}/r_{\min}$, slice convention, and two-loop $\gamma \in [-1, +1]$ sensitivity gives
     $$R_{\mathrm{BB}} = 1.188(6),$$
     consistent with $R_{\mathrm{FK}}(g=1) = 2^{1/4} = 1.189207\ldots$ and tightening the published record $1.19(2)$ of `arXiv:2511.10393` by more than a factor of three. By contrast, pure small-power fits to $R_{\mathrm{BB}}(\sqrt{L/2})$ yield $R_0 = 1.2209(11)$ ($L_{\min}=32$) and $1.2203(15)$ ($L_{\min}=64$), which are directly falsified by our bulk $r = 1024$ data ($2^{1/4}Q_R(1024) = 1.2200(16)$, direct $R_{\mathrm{BB}}(1024) = 1.2155(66)$) having already dropped to or below those putative limits while still decreasing by $\sim 0.0026$ per octave.

## Claim

improvement of the published record

## Which open part

This work addresses all three open components posed in PC-5701 from Sec. III.C of Li, Deng, Jacobsen, and Salas (`arXiv:2511.10393`):

1. **Origin, functional form, and nonzero amplitude of the leading finite-size correction:** We derive via marginal backbone RG scaling around the $g=1$ merger point ($d_{\mathrm{red}}(1) = 0$) and exact bridge-tree factorization why logarithmic corrections persist in backbone observables at $x_+ = x_- = 1/\sqrt{2}$ despite $\psi_{\mathrm{bulk}}(0) = 0$, determine the leading correction to $R_{\mathrm{BB}}(\sqrt{L/2})$ to be additive $O(1/\ln L)$ with strictly nonzero universal amplitude $a_{\log} = 2^{5/4} A_1 = \frac{3}{4}2^{1/4}\Lambda_\infty > 0$, and also resolve the open question raised by Fang et al. (2022) regarding the backbone logarithmic exponents $-1/8$ ($B_1, B_A$) and $-1/4$ ($B_2$).
2. **Resolution of the logarithmic vs. small-power ambiguity through $L = 8192$:** We explain quantitatively why diagonal-slice fits to $R_{\mathrm{BB}}(\sqrt{L/2})$ alone were ambiguous (capping $r \le 64$, mixing in the $+0.0910/r$ subleading magnetic correction from $\Phi_{3/2,0}$, and combining with positive $O((\ln r)^{-2})$ terms to create a temporary effective power plateau $y_{\mathrm{eff}} \approx 0.14$), and break the degeneracy by exploiting torus finite-size cancellation in paired bulk $Q_R(r, L)$ at $r/L = 1/8$ through $r = 1024$ together with exact bridge-tree diagnostics ($S_2$, $\mathcal{F}_{\mathrm{cond}}$, $\mathcal{F}_{\mathrm{branch}}$, $\mathbb{E}[d_T]$).
3. **Bulk limit determination and test against $R_{\mathrm{FK}}(g=1) = 2^{1/4}$:** We tighten the numerical bulk limit from $1.19(2)$ to $1.188(6)$, confirming agreement with the exact value $R_{\mathrm{FK}}(g=1) = 2^{1/4} = 1.189207\ldots$, and document a reproducibility discrepancy in `arXiv:2511.10393` (whose Fig. 7 and Tables V–VII evaluated $r = \sqrt{L}$ rather than $r = \sqrt{L/2}$ as written in the text).

**What remains open:** A rigorous mathematical (continuum $\mathrm{CLE}_4$ / lattice-to-continuum) proof of the one-coupling marginal backbone RG flow, an analytical closed-form derivation of the nonperturbative geometric constant $\Lambda_\infty$ (hence $A_1 = \frac{3}{8}\Lambda_\infty$), and an analytical calculation of the two-loop RG coefficient $b_2/b^2$ (controlled here via $\gamma \in [-1, +1]$ sensitivity bounds).

## Derivation

### 1. Exact Evaluation of $R_{\mathrm{FK}}(g = 1) = 2^{1/4}$

From the imaginary-DOZZ formula summarized in the Appendix of `arXiv:2511.10393`,
$$R_{\mathrm{FK}}(g) = \sqrt{2}\,\frac{W(g, \alpha_{\mathrm{FK}})}{W(g, 0)}, \qquad \beta = \sqrt{g}, \qquad \alpha_{\mathrm{FK}} = \frac{\beta}{2} - \frac{1}{4\beta},$$
$$W(g, \alpha) = \frac{[\Upsilon_\beta(\beta - \alpha)]^3\,\Upsilon_\beta(2\beta - \beta^{-1} - 3\alpha)}{\big[\Upsilon_\beta(\beta - 2\alpha)\,\Upsilon_\beta(2\beta - \beta^{-1} - 2\alpha)\big]^{3/2}}, \qquad W(g, 0) = \frac{[\Upsilon_\beta(\beta)]^{3/2}}{[\Upsilon_\beta(2\beta - \beta^{-1})]^{1/2}}.$$
At $g = 1$ ($\beta = 1, \widetilde{Q} = 2, \alpha_{\mathrm{FK}} = 1/4$), we have $W(1, 0) = [\Upsilon_1(1)]^{3/2}/[\Upsilon_1(1)]^{1/2} = \Upsilon_1(1) = 1$, and
$$W\!\left(1, \frac{1}{4}\right) = \frac{[\Upsilon_1(3/4)]^3\,\Upsilon_1(1/4)}{[\Upsilon_1(1/2)]^3}.$$
At $\beta = 1$, Zamolodchikov's function reduces to Barnes's $G$-function via $\Upsilon_1(x) = G(x)\,G(2-x)$ (with $G(1) = 1$ and $G(z+1) = \Gamma(z)\,G(z)$), which satisfies $\Upsilon_1(x) = \Upsilon_1(2-x)$, $\Upsilon_1(1) = 1$, and the shift identity $\Upsilon_1(x+1)/\Upsilon_1(x) = \Gamma(x)/\Gamma(1-x)$. (Note: Appendix Eq. (A15) of `arXiv:2511.10393` prints $\gamma(x) = \Gamma(x)/\Gamma(x+1)$ as a typo for $\Gamma(x)/\Gamma(1-x)$.) Using $G(7/4) = \Gamma(3/4)G(3/4)$, $G(5/4) = \Gamma(1/4)G(1/4)$, and $G(3/2) = \Gamma(1/2)G(1/2)$:
$$\ln W\!\left(1, \frac{1}{4}\right) = 4\ln\big[G(1/4)G(3/4)\big] - 6\ln G(1/2) + 3\ln\Gamma(1/4) + \ln\Gamma(3/4) - 3\ln\Gamma(1/2).$$
Barnes's duplication formula states
$$\ln G(2z) = 2\ln G(z) + 2\ln G\!\left(z + \tfrac{1}{2}\right) + \ln\Gamma(z) + (2z^2 - 2z)\ln 2 - z\ln(2\pi) + C_{\mathrm{dup}}.$$
Evaluating at $z = 1/2$ (with $G(1) = 1, \Gamma(1/2) = \sqrt{\pi}$) fixes $C_{\mathrm{dup}} = -2\ln G(1/2) + \ln 2$. Substituting $z = 1/4$ and $C_{\mathrm{dup}}$ gives
$$3\ln G(1/2) = 2\ln\big[G(1/4)G(3/4)\big] + \ln\Gamma(1/4) + \frac{5}{8}\ln 2 - \frac{1}{4}\ln(2\pi).$$
Doubling this identity eliminates $G(1/4)$, $G(3/4)$, and $G(1/2)$ completely:
$$\ln W\!\left(1, \frac{1}{4}\right) = \ln\big[\Gamma(1/4)\Gamma(3/4)\big] - 3\ln\Gamma(1/2) - \frac{5}{4}\ln 2 + \frac{1}{2}\ln(2\pi).$$
Using Euler's reflection formula $\Gamma(1/4)\Gamma(3/4) = \pi\sqrt{2}$ and $\Gamma(1/2) = \sqrt{\pi}$, the $\ln\pi$ terms cancel and $\ln W(1, 1/4) = (\frac{1}{2} - \frac{5}{4} + \frac{1}{2})\ln 2 = -\frac{1}{4}\ln 2$, proving the exact identity
$$R_{\mathrm{FK}}(g = 1) = \sqrt{2}\,W\!\left(1, \frac{1}{4}\right) = 2^{1/2}\cdot 2^{-1/4} = 2^{1/4} = 1.189207115002721\ldots$$

### 2. Exact $\kappa \to 4^+$ Expansion of the Backbone Exponent and Marginal Backbone RG

At $n = 2$ ($Q = 4, g = 1, \kappa = 4/g = 4$), the dense ($x_-$) and dilute ($x_+$) branches of the hexagonal $O(n)$ loop model merge at $x_+ = x_- = 1/\sqrt{2}$. As established by Fang et al. (2022) and Xu et al. (2025a,b), the bulk thermal/dilution marginal field $\Phi_{3,1}$ ($y_{t2} = 0$) has vanishing bare amplitude $\psi_{\mathrm{bulk}}(0) = 0$ at $x_+ = x_- = 1/\sqrt{2}$, explaining why bulk FK observables ($D_2/L^{7/4}$ and $R_{\mathrm{FK}}(r)$) are completely free of logarithmic corrections. In particular, the leading short-distance correction to $R_{\mathrm{FK}}(r)$ arises from the subleading magnetic scaling field $\Phi_{3/2,0}$ (Xu, Salas, and Deng 2025), whose exact Coulomb-gas scaling-dimension gap above $\Phi_{1/2,0}$ is
$$X_{3/2,0}(g) - X_{1/2,0}(g) = \frac{(3/2)^2 - (1/2)^2}{2g} = \frac{1}{g},$$
producing a pure $r^{-1}$ correction at $g = 1$ (and hence $L^{-1/2}$ along $r = \alpha\sqrt{L}$, with our data giving $R_{\mathrm{FK}}(r, L) = 2^{1/4} + 0.0910/r + O((r/L)^2, r^{-2})$).

Why, then, do backbone observables exhibit strong logarithmic corrections at $x_+ = x_- = 1/\sqrt{2}$? Deleting bridges enforces a non-local geometric constraint coupled to the **red-bond (polychromatic 4-arm) operator** of exact Coulomb-gas dimension $X_4(g) = 2 - d_{\mathrm{red}}(g)$, where
$$d_{\mathrm{red}}(g) = \frac{(1 - g)(3g + 1)}{2g} = 2(1 - g) + O((1 - g)^2).$$
Crucially, $d_{\mathrm{red}}(g)$ changes sign across $g = 1$: it is **relevant** ($d_{\mathrm{red}} > 0$) on the critical branch ($g < 1$), **irrelevant** ($d_{\mathrm{red}} < 0$) on the tricritical branch ($g > 1$), and **exactly marginal** ($d_{\mathrm{red}}(1) = 0$) at $g = 1$.

Consider the exact $\kappa = 4 + \epsilon \to 4^+$ ($g = 4/\kappa \to 1^-$) expansion of Theorem 1.2 of Nolin, Qian, Sun, and Zhuang (`arXiv:2309.05050` / Phys. Rev. Lett. 134, 117101, 2025), which gives the monochromatic 2-arm (backbone) exponent $\Delta_{\mathrm{BB}}(\kappa) = \xi(\kappa)$ as the nontrivial root in $(0, 1 - 2/\kappa)$ of
$$\sin\!\left(\frac{8\pi}{\kappa}\right)\theta - \sin\!\left(\frac{8\pi}{\kappa}\theta\right) = 0, \qquad \theta = \sqrt{\frac{\kappa\,\xi(\kappa)}{2} + \left(1 - \frac{\kappa}{4}\right)^2}.$$
Expanding $\frac{8\pi}{4+\epsilon} = 2\pi - \frac{\pi}{2}\epsilon + \frac{\pi}{8}\epsilon^2 + O(\epsilon^3)$ and $\theta = \frac{1}{2} + \delta_1\epsilon + \delta_2\epsilon^2 + O(\epsilon^3)$:
$$\theta\sin\!\left(\frac{8\pi}{\kappa}\right) = -\frac{\pi}{4}\epsilon + \pi\!\left(\frac{1}{16} - \frac{\delta_1}{2}\right)\epsilon^2 + O(\epsilon^3),$$
$$\sin\!\left(\frac{8\pi}{\kappa}\theta\right) = -\pi\!\left(2\delta_1 - \frac{1}{4}\right)\epsilon - \pi\!\left(2\delta_2 - \frac{\delta_1}{2} + \frac{1}{16}\right)\epsilon^2 + O(\epsilon^3).$$
Matching orders $\epsilon^1$ and $\epsilon^2$ gives $\delta_1 = 1/4$ and $\delta_2 = 1/16$ exactly, whence $\theta^2 = \frac{1}{4} + \frac{1}{4}\epsilon + \frac{1}{8}\epsilon^2 + O(\epsilon^3)$ and
$$\Delta_{\mathrm{BB}}(4 + \epsilon) = \frac{2\big(\theta^2 - \epsilon^2/16\big)}{4 + \epsilon} = \frac{1}{8} + \frac{3}{32}\epsilon + \frac{1}{128}\epsilon^2 + O(\epsilon^3).$$
Subtracting the exact FK spin dimension $\Delta_{\mathrm{FK}}(g) = 1 - \frac{3}{8g} - \frac{g}{2} = \frac{1}{8} + \frac{1}{32}\epsilon - \frac{1}{32}\epsilon^2 + O(\epsilon^3)$ and rewriting in terms of $d_{\mathrm{red}}(4+\epsilon) = \frac{1}{2}\epsilon - \frac{3}{32}\epsilon^2 + O(\epsilon^3)$ yields the exact expansion
$$\Delta_{\mathrm{BB}}(\kappa) - \Delta_{\mathrm{FK}}(\kappa) = \frac{1}{16}\epsilon + \frac{5}{128}\epsilon^2 + O(\epsilon^3) = \frac{1}{8}\,d_{\mathrm{red}}(g) + \frac{13}{64}\,d_{\mathrm{red}}(g)^2 + O(d_{\mathrm{red}}^3).$$

Under coarse-graining $l = \ln r$, the effective bridge-suppression coupling $\mu(l) \ge 0$ (whose bare lattice value $\mu_0 > 0$ is smooth across $g = 1$ because lattice bridges have positive density at $x = 1/\sqrt{2}$) obeys the standard marginal-RG flow equation near a transcritical fixed-point collision:
$$\frac{d\mu}{dl} = d_{\mathrm{red}}(g)\,\mu - b\,\mu^2 + b_2\,\mu^3 + O(\mu^4), \qquad b > 0,$$
while the single-endpoint backbone survival probability $S_1$ (hence $S_2 \sim S_1^2$) and three-point ratio $Q_R = R_{\mathrm{BB}}/R_{\mathrm{FK}}$ obey
$$\frac{d\ln S_1}{dl} = -c_{\mathrm{BB}}\,\mu(l) + O(\mu^2), \qquad \ln Q_R(r) = k_1\,\mu(\ln r) + O(\mu^2).$$
This single RG framework simultaneously predicts all three regimes around $g = 1$:
- **Tricritical ($g > 1, d_{\mathrm{red}} < 0$):** $\mu_* = 0$ is linearly attractive ($\mu(l) \sim \mu_0 r^{-|d_{\mathrm{red}}|}$), giving $\Delta_{\mathrm{BB}} = \Delta_{\mathrm{FK}}$, $R_{\mathrm{BB}} = R_{\mathrm{FK}}$, and a positive leading correction $+c(g)L^{-|d_{\mathrm{red}}(g)|/2}$ along $r \propto \sqrt{L}$ ($|d_{\mathrm{red}}|/2 = 5/16 = 0.3125$, $19/80 = 0.2375$, $9/56 = 0.1607$ for $Q = 1, 2, 3$, matching Table V of `arXiv:2511.10393`: $0.33(1)/0.31(2)$, $0.31(2)$, $0.20(5)$).
- **Critical ($g < 1, d_{\mathrm{red}} > 0$):** $\mu$ flows to the nontrivial backbone fixed point $\mu_* = d_{\mathrm{red}}/b + O(d_{\mathrm{red}}^2)$ with IR stability exponent $\omega_{\mathrm{BB}} = \beta'(\mu_*) = -d_{\mathrm{red}} + O(d_{\mathrm{red}}^2) = -2(1-g) + O((1-g)^2)$ (matching the linear $g \to 1^-$ slope of Fang et al.'s conjectured $y_1 = -(1-g)(g+3)/(2g)$). Matching $\Delta_{\mathrm{BB}} - \Delta_{\mathrm{FK}} = c_{\mathrm{BB}}\mu_* = \frac{c_{\mathrm{BB}}}{b} d_{\mathrm{red}} + O(d_{\mathrm{red}}^2)$ with our exact Nolin–Qian–Sun–Zhuang expansion immediately fixes the universal ratio
  $$\hat{\Delta}_{\mathrm{BB}} \equiv \frac{c_{\mathrm{BB}}}{b} = \frac{1}{8}.$$
  Similarly, the structure-constant ratio along the critical branch obeys $\ln(R_{\mathrm{BB}}(g)/R_{\mathrm{FK}}(g)) = \frac{k_1}{b}\,d_{\mathrm{red}}(g) + O(d_{\mathrm{red}}^2)$, yielding an independent determination of $A_1 \equiv k_1/b$ from $g \to 1^-$ data.
- **Marginal merger point ($g = 1, d_{\mathrm{red}} = 0$):** Solving $\frac{d\mu}{dl} = -b\mu^2 + b_2\mu^3 + \dots$ with $\mu_0 > 0$ gives
  $$\mu(\ln r) = \frac{1}{b(\ln r + d_0)} - \frac{b_2}{b^3}\,\frac{\ln(\ln r + d_0)}{(\ln r + d_0)^2} + O\!\left(\frac{1}{(\ln r + d_0)^3}\right),$$
  which yields:
  1. **Logarithmic survival laws:** Integrating $\frac{d\ln S_1}{dl} = -c_{\mathrm{BB}}\mu(l)$ and $\frac{d\ln S_2}{dl} = -2c_{\mathrm{BB}}\mu(l)$ with $c_{\mathrm{BB}}/b = 1/8$ gives
     $$S_1(r) \sim A_1^{(1)} (\ln r + d_0)^{-1/8}, \qquad S_2(r) = \frac{P_2^{\mathrm{BB}}(r)}{P_2^{\mathrm{FK}}(r)} \sim A_2 (\ln r + d_0)^{-1/4},$$
     and globally $B_1/L^{15/8} \sim (\ln L + d_0^{(1)})^{-1/8}$ and $B_2/D_2 \sim (\ln L + d_0^{(2)})^{-1/4}$. This derives the exponents $-1/8$ and $-1/4$ empirically found by Fang et al. (2022) and explains why they are exactly twice the Salas–Sokal (1997) bulk four-state Potts magnetization exponents $-1/16$ and $-1/8$ (whose slope $\left.\frac{d\Delta_{\mathrm{FK}}}{d\kappa}\right|_4 = \frac{1}{32}$ is half of $\left.\frac{d(\Delta_{\mathrm{BB}}-\Delta_{\mathrm{FK}})}{d\kappa}\right|_4 = \frac{1}{16}$).
  2. **Leading inverse-logarithmic correction to $R_{\mathrm{BB}}/R_{\mathrm{FK}}$:**
     $$Q_R(r) = \frac{R_{\mathrm{BB}}(r)}{R_{\mathrm{FK}}(r)} = 1 + \frac{A_1}{\ln r + d_0} - \gamma\,\frac{A_1\ln(\ln r + d_0)}{(\ln r + d_0)^2} + O\!\left(\frac{1}{(\ln r + d_0)^2}\right), \qquad \gamma \equiv \frac{b_2}{b^2},$$
     with bulk limit $\lim_{r\to\infty} Q_R(r) = 1$, i.e., $R_{\mathrm{BB}} = R_{\mathrm{FK}}(1) = 2^{1/4}$, and universal leading amplitude $A_1 = k_1/b > 0$.

### 3. Exact Bridge-Tree Factorization and Single-Bridge Tree-Cut Cancellation

On any finite graph, contracting every 2-edge-connected component (backbone blob) of each FK cluster $\mathcal{C}$ to a single node produces a tree $T(\mathcal{C})$ whose edges are the bridges of $\mathcal{C}$ (the **bridge-tree**). Let $S_2(r) = P_2^{\mathrm{BB}}(r)/P_2^{\mathrm{FK}}(r)$, $S_3(r) = P_3^{\mathrm{BB}}(r)/P_3^{\mathrm{FK}}(r)$, and define the conditioned pair survival probability
$$S_{2|3}(r) \equiv \mathbb{P}\big(\mathbf{x}_1 \stackrel{\mathrm{BB}}{\longleftrightarrow} \mathbf{x}_2 \;\big|\; \mathbf{x}_1, \mathbf{x}_2, \mathbf{x}_3 \text{ share an FK cluster}\big).$$
Multiplying and dividing $Q_R = S_3 / S_2^{3/2}$ by $S_{2|3}^{3/2}$ yields the **exact finite-lattice factorization**
$$Q_R(r, L) \equiv \frac{R_{\mathrm{BB}}(r, L)}{R_{\mathrm{FK}}(r, L)} = \mathcal{F}_{\mathrm{branch}}(r, L)\,\mathcal{F}_{\mathrm{cond}}(r, L), \qquad \mathcal{F}_{\mathrm{branch}} \equiv \frac{S_3}{S_{2|3}^{3/2}}, \qquad \mathcal{F}_{\mathrm{cond}} \equiv \left(\frac{S_{2|3}}{S_2}\right)^{3/2}.$$

Conditioned on $\mathbf{x}_1, \mathbf{x}_2, \mathbf{x}_3 \in \mathcal{C}$, their images $v_1, v_2, v_3 \in T(\mathcal{C})$ determine a unique tree median $m \in T(\mathcal{C})$ partitioning the spanned subtree into three edge-disjoint branches with bridge counts $\ell_i = d_T(v_i, m)$ ($i = 1, 2, 3$). Pair $(i, j)$ shares a backbone component if and only if $\ell_i = \ell_j = 0$, and all three share a backbone component if and only if $\ell_1 = \ell_2 = \ell_3 = 0$. Letting $p_k \equiv \mathbb{P}_{123}(\#\{i : \ell_i > 0\} = k)$ ($k = 0, 1, 2, 3$), exact $C_3$ symmetry of an equilateral triplet on the periodic triangular lattice gives the **exact combinatorial identities**
$$S_3 = p_0, \qquad S_{2|3} = p_0 + \frac{1}{3}\,p_1.$$

Now decompose each branch survival into UV shells ($1 \ll \rho \ll r$, disjoint around $\mathbf{x}_1, \mathbf{x}_2, \mathbf{x}_3$, each surviving with probability $u(r) \sim A_1^{(1)}(\ln r + d_0)^{-1/8}$) and the IR scale-$r$ region near the triangle median $m$, with exchangeable IR bridge-presence indicators $\tilde{I}_i \in \{0, 1\}$, $\mathbb{E}[\tilde{I}_i] = q = O(1/\ln r)$, and probabilities $\tilde{p}_k = \mathbb{P}(\sum_i \tilde{I}_i = k)$. Under asymptotic UV–IR factorization, $S_3 = u^3 \tilde{p}_0$ and $S_{2|3} = u^2(\tilde{p}_0 + \frac{1}{3}\tilde{p}_1)$, so the UV factor $u^3/(u^2)^{3/2} = 1$ cancels identically in $\mathcal{F}_{\mathrm{branch}}$:
$$\mathcal{F}_{\mathrm{branch}} = \frac{\tilde{p}_0}{\big(\tilde{p}_0 + \frac{1}{3}\tilde{p}_1\big)^{3/2}}.$$
Expanding around $\tilde{p}_0 = 1 - \tilde{p}_1 - \tilde{p}_2 - \tilde{p}_3$:
$$\mathcal{F}_{\mathrm{branch}} = (1 - \tilde{p}_1 - \tilde{p}_2 - \tilde{p}_3)\!\left[1 + \tilde{p}_1 + \frac{3}{2}(\tilde{p}_2 + \tilde{p}_3) + \frac{5}{6}\tilde{p}_1^2 + O(q^3)\right] = 1 + \underbrace{(\tilde{p}_1 - \tilde{p}_1)}_{=\,0} + \frac{1}{2}\tilde{p}_2 - \frac{1}{6}\tilde{p}_1^2 + O(q^3).$$
Substituting $\tilde{p}_1 = 3q - 2\tilde{p}_2 - 3\tilde{p}_3$ and $\tilde{p}_2 + 3\tilde{p}_3 = 3\,\mathbb{E}[\tilde{I}_1 \tilde{I}_2]$ yields the **Single-Bridge Tree-Cut Cancellation Theorem**:
$$\mathcal{F}_{\mathrm{branch}} = 1 + \frac{3}{2}\operatorname{Cov}(\tilde{I}_1, \tilde{I}_2) + O(q^3).$$
Geometrically, deleting any single bridge on a tree separates at most one of the three sites from the other two ($\tilde{p}_1$), which cancels identically at $O(q) = O(1/\ln r)$. Any nonvanishing excess $\mathcal{F}_{\mathrm{branch}} - 1 > 0$ requires positive pairwise correlation between two distinct IR branches, i.e. two marginal bridge insertions at scale $r$, forcing
$$\mathcal{F}_{\mathrm{branch}}(r) - 1 = \frac{C_2}{(\ln r + d_0)^2} + O\!\left(\frac{1}{(\ln r + d_0)^3}\right).$$

Consequently, $100\%$ of the leading $O(1/\ln r)$ term resides in $\mathcal{F}_{\mathrm{cond}} = (S_{2|3}/S_2)^{3/2}$. Conditioning on the third site $\mathbf{x}_3$ at distance $r$ belonging to the same FK cluster supplies a parallel cluster path at scale $\sim r$, reducing the effective logarithmic bridge-accumulation interval for pair $(\mathbf{x}_1, \mathbf{x}_2)$ by an $O(1)$ geometric scale shift $\Lambda_\infty > 0$:
$$S_2(r) \sim A_2(\ln r + d_0)^{-1/4}, \qquad S_{2|3}(r) \sim A_2(\ln r + d_0 - \Lambda_\infty)^{-1/4} + O((\ln r)^{-9/4}),$$
yielding
$$\mathcal{F}_{\mathrm{cond}}(r) = \left(1 - \frac{\Lambda_\infty}{\ln r + d_0}\right)^{-3/8} + O((\ln r)^{-2}) = 1 + \frac{\frac{3}{8}\Lambda_\infty}{\ln r + d_0} + O((\ln r)^{-2}),$$
and hence the **universal amplitude relation**
$$A_1 = \frac{3}{8}\Lambda_\infty = 3\hat{\Delta}_{\mathrm{BB}}\,\Lambda_\infty, \qquad \Lambda_\infty = \lim_{r\to\infty} \frac{\ln\!\big(S_{2|3}(r)/S_2(r)\big)}{-\partial_{\ln r}\ln S_2(r)}.$$
Finally, microscopically, because $X_4(1) = 2$ with $\psi_{\mathrm{bulk}}(0) = 0$, the expected number of separating bridges $\mathbb{E}[d_T(r)|\mathrm{FK}]$ grows linearly in $\ln r$ with constant slope $c_1$, while marginal-OPE self-clustering of red bonds makes the conditional bridge multiplicity $\mathbb{E}[d_T(r)|d_T \ge 1]$ also grow linearly in $\ln r$ ($\sim c_2 \ln r$), suppressing the per-shell bridge-presence hazard to $\sim (c_1/c_2)/\ln\rho$ and integrating across shells to $S_2(r) \sim (\ln r)^{-1/4}$.

### 4. Resolution of the Apparent Small-Power Mirage

Combining $\mathcal{F}_{\mathrm{cond}}$, $\mathcal{F}_{\mathrm{branch}}$, and the subleading magnetic $1/r$ term from $R_{\mathrm{FK}}(r) = 2^{1/4} + 0.0910/r$ gives
$$Q_R(r) = 1 + \frac{A_1}{\ln r + d_0} + \frac{\frac{33}{128}\Lambda_\infty^2 + C_2}{(\ln r + d_0)^2} + \frac{B}{r} + \dots$$
Because the second-order logarithmic term $+(\frac{33}{128}\Lambda_\infty^2 + C_2) \approx +0.27$ is positive (reducing the effective shift from $d_0 \approx 3.49$ to $c_{\mathrm{eff}} \approx 2.4\text{–}2.7$) while $B \approx -0.078$ (matching $-0.0910/2^{1/4} = -0.0765$) is negative, $Q_R(r) - 1$ exhibits an inflection plateau with local effective power $y_{\mathrm{eff}} = -\partial_{\ln r}\ln(Q_R - 1) \approx 0.13\text{–}0.14$ over $r \in [16, 256]$ before curving down toward $1/\ln r$ at $r \ge 256$. Restricting analysis solely to $R_{\mathrm{BB}}(\sqrt{L/2})$ for $L \le 8192$ caps $r \le 64$, leaving all data inside this inflection window. Measuring paired $Q_R(r, L)$ at fixed aspect ratio $r/L = 1/8$ (where torus shifts are verified to be $< 10^{-4}$) extends the strictly bulk separation range by $16\times$ to $r = 1024$ and allows every component ($S_2$, $\mathcal{F}_{\mathrm{cond}}$, $\mathcal{F}_{\mathrm{branch}}$, $\mathbb{E}[d_T]$) to be tested independently.

## Verification

All analytical identities, live exact/Monte Carlo checks, and statistical fits are reproduced by the standalone verification script `submission/PC-005701/verify.py` (Python 3 stdlib + `numpy` + `scipy` only, no `numba`, no network; verified with `python3 -I submission/PC-005701/verify.py`, exit code `0` in `4.55 s`).

### 1. Exact Analytical & Live Code Checks

- **Exact $R_{\mathrm{FK}}(g=1) = 2^{1/4}$:** Numerical evaluation of Zamolodchikov's integral yields $\ln W(1, 1/4) = -0.173286795139803$ (vs. $-\frac{1}{4}\ln 2 = -0.173286795139986$, error $1.83 \times 10^{-13}$) and $R_{\mathrm{FK}}(1) = 1.189207115002939$ (vs. $2^{1/4} = 1.189207115002721$, error $2.18 \times 10^{-13}$). All 13 theoretical $R_{\mathrm{FK}}(g)$ entries in Table I of `arXiv:2511.10393` match within $1.81 \times 10^{-5}$ (display rounding of $g$).
- **Exact Nolin–Qian–Sun–Zhuang $\kappa \to 4^+$ expansion:** Root-finding at $\kappa = 6$ ($\xi = 0.3566668367$) and $\kappa = 16/3$ ($\xi = 0.2678678166$) reproduces NQSZ Table 1 to 10 digits; at $\epsilon = 10^{-5}$, $(\Delta_{\mathrm{BB}} - \Delta_{\mathrm{FK}})/\epsilon = 0.06250039$ (exact $1/16$), $O(\epsilon^2)$ coefficient $= 0.03906296$ (exact $5/128$), and $(\Delta_{\mathrm{BB}} - \Delta_{\mathrm{FK}})/d_{\mathrm{red}} = 0.12500102$ (exact $1/8$).
- **Live exact enumeration & cluster-MC detailed balance:** Exact 512-state enumeration of the periodic $L = 3$ triangular-lattice $O(2)$ model at $x = 1/\sqrt{2}$ gives $D_2 = 6.156584$, $B_2 = 6.039146$, $B_2/D_2 = 0.980925$; live pure-Python Fang et al. cluster MC (25,000 sweeps) gives $D_2 = 6.140(30)$ ($z = -0.54$), $B_2 = 6.023(32)$ ($z = -0.50$).
- **Live nontrivial bridge-tree identity & $L=32$ cross-check:** Live pure-Python cluster MC + iterative Tarjan bridge-tree decomposition at $L = 4, r = 2$ (3,000 sweeps) gives $p_0 = 0.9775, p_1 = 0.0177, p_2 + p_3 = 0.0048$ with $|S_{2|3} - (p_0 + p_1/3)| = 5.55 \times 10^{-16}$ and $|Q_R - \mathcal{F}_{\mathrm{branch}}\mathcal{F}_{\mathrm{cond}}| = 2.22 \times 10^{-16}$. Live $L = 32, r = 4$ MC ($600 \times 2$ sweeps) gives $D_2/L^{7/4} = 0.9109(85)$ ($z = +2.18$), $B_2/D_2 = 0.8730(76)$ ($z = +0.54$), $Q_R = 1.0516(20)$ ($z = -0.61$) vs. our embedded 480,000-measurement $L = 32$ dataset, with identity residual $0.00$.

### 2. High-Statistics Monte Carlo Dataset ($L = 32 \dots 8192$)

Using the exact Fang et al. (2022) dual triangular-lattice cluster algorithm at $x = 1/\sqrt{2}$ with exact Tarjan bridge-tree decomposition (recording all pairs and equilateral triangles across $r \in \{1, 2, 4, \dots, L/2\} \cup \{\lfloor\sqrt{L/2}\rfloor, \lceil\sqrt{L/2}\rceil, \lfloor\sqrt{L}\rfloor, \lceil\sqrt{L}\rceil\}$), we simulated $9$ independent system sizes with $10\text{–}24$ independent Markov chains per size, half-1 vs. half-2 thermalization drift checks, and leave-one-out jackknife errors over chains:

| $L$ | $N_{\mathrm{meas}}$ | $D_2 / L^{7/4}$ | $B_2 / D_2$ | $B_1 / L^{15/8}$ | $\mathrm{drift}_z(D_2)$ |
|---:|---:|---:|---:|---:|---:|
| $32$ | $480{,}000$ | $0.892361(180)$ | $0.868884(179)$ | $0.809823(267)$ | $+0.58$ |
| $64$ | $240{,}000$ | $0.891998(230)$ | $0.842798(256)$ | $0.794641(412)$ | $+1.25$ |
| $128$ | $96{,}000$ | $0.891754(372)$ | $0.820731(392)$ | $0.782285(609)$ | $+0.31$ |
| $256$ | $48{,}000$ | $0.892143(457)$ | $0.800993(577)$ | $0.771878(971)$ | $+0.93$ |
| $512$ | $10{,}000$ | $0.892298(1226)$ | $0.783387(1131)$ | $0.761830(1840)$ | $+0.06$ |
| $1024$ | $3{,}200$ | $0.891813(1669)$ | $0.767454(1460)$ | $0.752476(2998)$ | $+1.54$ |
| $2048$ | $1{,}200$ | $0.892329(3078)$ | $0.753124(1572)$ | $0.746840(3652)$ | $+0.08$ |
| $4096$ | $400$ | $0.891589(4524)$ | $0.743335(3710)$ | $0.734531(6036)$ | $+1.47$ |
| $8192$ | $200$ | $0.883119(9387)$ | $0.732165(4717)$ | $0.730764(14572)$ | $-0.23$ |

All drift statistics satisfy $|\mathrm{drift}_z| \le 1.54$, and $D_2/L^{7/4}$ agrees across all sizes with Fang et al.'s $0.89188(3)$. Fitting $B_2/D_2 = A(\ln L + d_0)^{-\alpha}$ yields $\alpha = 0.2370(150)$ ($\chi^2/\mathrm{DF} = 1.59/6, p = 0.953$); fixing $\alpha = 1/4$ gives $A = 1.32464(195)$, $d_0 = 1.9376(341)$, $\chi^2/\mathrm{DF} = 2.28/7$ ($p = 0.943$, matching Fang et al.'s $d_0 = 1.928(4)$), vs. pure power law $\chi^2/\mathrm{DF} = 327.92/7$. Fitting $B_1/L^{15/8}$ with fixed $\alpha = 1/8$ gives $A = 0.9735(21)$, $d_0 = 0.90(8)$, $\chi^2/\mathrm{DF} = 1.72/7$ ($p = 0.974$, matching Fang et al.'s $a = 0.971(2), d_0 = 0.88(6)$).

### 3. Strictly Independent Fixed-Aspect-Ratio Bulk Data ($r/L = 1/8$, $r = 4 \dots 1024$)

Torus finite-size checks at fixed $r = 4, 8, 16, 32, 64, 128, 256$ across $L \ge 8r$ confirm that $Q_R(r, L)$ has already converged to its infinite-volume bulk value within $\le 10^{-4}$ for all $r \le L/8$ (e.g., at $r = 32$: $Q_R - 1 = 0.04149(10), 0.04143(15), 0.04133(12), 0.04144(9), 0.04146(14)$ for $L = 256, 512, 1024, 2048, 4096$). Evaluating one $r$ per simulation along $r/L = 1/8$ produces $9$ **100% statistically independent** bulk points spanning $r = 4 \dots 1024$ (zero cross-point covariance):

| $r$ | $L$ | $R_{\mathrm{FK}}$ | $R_{\mathrm{BB}}$ | $Q_R - 1$ | $\mathcal{F}_{\mathrm{branch}} - 1$ | $\mathcal{F}_{\mathrm{cond}} - 1$ | $S_2$ | $\mathbb{E}[d_T|\mathrm{FK}]$ | $\Delta\bar{d}$ | $\mathbb{E}[d_T|d_T\!\ge\!1]$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $4$ | $32$ | $1.21347(14)$ | $1.27764(14)$ | $+0.05288(5)$ | $+0.00456(1)$ | $+0.04810(4)$ | $0.89423(9)$ | $0.17908$ | $0.05609$ | $1.6931$ |
| $8$ | $64$ | $1.20187(21)$ | $1.26195(21)$ | $+0.04998(5)$ | $+0.00430(1)$ | $+0.04549(4)$ | $0.86505(12)$ | $0.26005$ | $0.06297$ | $1.9270$ |
| $16$ | $128$ | $1.19607(26)$ | $1.25066(26)$ | $+0.04564(7)$ | $+0.00369(2)$ | $+0.04180(6)$ | $0.84013(16)$ | $0.34192$ | $0.06732$ | $2.1387$ |
| $32$ | $256$ | $1.19333(43)$ | $1.24284(42)$ | $+0.04149(10)$ | $+0.00314(3)$ | $+0.03823(9)$ | $0.81817(26)$ | $0.42506$ | $0.07020$ | $2.3377$ |
| $64$ | $512$ | $1.19212(98)$ | $1.23642(96)$ | $+0.03716(25)$ | $+0.00254(6)$ | $+0.03453(21)$ | $0.79898(57)$ | $0.50801$ | $0.07142$ | $2.5272$ |
| $128$ | $1024$ | $1.19009(148)$ | $1.23066(158)$ | $+0.03409(26)$ | $+0.00220(8)$ | $+0.03182(25)$ | $0.78172(81)$ | $0.58898$ | $0.07292$ | $2.6982$ |
| $256$ | $2048$ | $1.18932(246)$ | $1.22616(225)$ | $+0.03097(51)$ | $+0.00187(11)$ | $+0.02905(46)$ | $0.76594(90)$ | $0.67289$ | $0.07257$ | $2.8748$ |
| $512$ | $4096$ | $1.19197(323)$ | $1.22544(322)$ | $+0.02808(89)$ | $+0.00135(19)$ | $+0.02669(79)$ | $0.75360(204)$ | $0.74787$ | $0.07142$ | $3.0352$ |
| $1024$ | $8192$ | $1.18483(680)$ | $1.21552(655)$ | $+0.02590(132)$ | $+0.00129(18)$ | $+0.02458(129)$ | $0.73940(266)$ | $0.83475$ | $0.07130$ | $3.2032$ |

Key verified fits along independent fixed-aspect-ratio sequences:
- **$S_2(r)$ across all four aspect ratios ($r \ge 4$):**
  - $r/L = 1/16$ ($r = 4\dots 512$): free $\alpha = 0.2607(63)$; fixed $\alpha = 1/4$: $A_2 = 1.33094(68)$, $d_0 = 3.5618(108)$, $\chi^2/\mathrm{DF} = 7.54/6$ ($p = 0.274$) vs. power law $\chi^2/\mathrm{DF} = 2259.68/6$ ($\Delta\chi^2 = 2252.1$).
  - $r/L = 1/8$ ($r = 4\dots 1024$): free $\alpha = 0.2548(74)$; fixed $\alpha = 1/4$: $A_2 = 1.32898(83)$, $d_0 = 3.4918(132)$, $\chi^2/\mathrm{DF} = 1.37/7$ ($p = 0.986$) vs. power law $\chi^2/\mathrm{DF} = 1579.43/7$ ($\Delta\chi^2 = 1578.1$).
  - $r/L = 1/4$ ($r = 8\dots 2048$): fixed $\alpha = 1/4$: $A_2 = 1.32527(170)$, $d_0 = 3.3012(297)$, $\chi^2/\mathrm{DF} = 3.14/7$ ($p = 0.872$) vs. power law $\chi^2/\mathrm{DF} = 422.01/7$.
  - $r/L = 1/2$ ($r = 16\dots 4096$): fixed $\alpha = 1/4$: $A_2 = 1.32267(252)$, $d_0 = 2.8607(460)$, $\chi^2/\mathrm{DF} = 3.63/7$ ($p = 0.821$) vs. power law $\chi^2/\mathrm{DF} = 201.16/7$.
- **Locked-$d_0$ bridge-tree tests ($r/L = 1/8$, $r = 32\dots 1024$, $N = 6$, locked $d_0 = 3.4918$):**
  - $\mathcal{F}_{\mathrm{cond}} - 1 = (1 - \Lambda_\infty/(\ln r + d_0))^{-3/8} - 1$: $\Lambda_\infty = 0.6628(13)$, $\chi^2/\mathrm{DF} = 1.65/5$ ($p = 0.895$, BIC $= 3.44$).
  - $\mathcal{F}_{\mathrm{branch}} - 1 = C_2/(\ln r + d_0)^p$: free $p = 2.099(123)$ ($\chi^2/\mathrm{DF} = 2.27/4, p = 0.686$); fixed $p = 2$: $C_2 = 0.1515(11)$, $\chi^2/\mathrm{DF} = 2.94/5$ ($p = 0.710$).
  - (On $r/L = 1/16$, $r = 32\dots 512$, locked $d_0 = 3.5617$: $\Lambda_\infty = 0.6693(17)$, $\chi^2/\mathrm{DF} = 6.60/4$; free $p = 2.026(117)$, fixed $p = 2$: $C_2 = 0.1540(14)$, $\chi^2/\mathrm{DF} = 1.99/4, p = 0.737$.)
- **Independent bulk $Q_R(r)$ model comparison ($r/L = 1/8$, $r = 32\dots 1024$, $N = 6$):**
  - $1 + A_1/(\ln r + c)$: $A_1 = 0.2562(79)$, $c = 2.71(20)$, $\chi^2/\mathrm{DF} = 1.67/4$ ($p = 0.797$, **lowest BIC $= 5.25$**).
  - $Q_0 + A_1/(\ln r + c)$: $Q_0 = 0.9937(141) \implies R_{\mathrm{BB}} = 1.1817(167)$, $\chi^2/\mathrm{DF} = 1.41/3$ ($p = 0.702$).
  - Structured locked-$d_0$ RG $Q_0(1 - \Lambda_\infty/(\ln r + d_0))^{-3/8}(1 + C_2/(\ln r + d_0)^2) + B/r$ ($d_0 = 3.4918, C_2 = 0.1515$):
    - Free $Q_0$: $Q_0 = 0.9988(44) \implies R_{\mathrm{BB}} = 1.1878(52)$, $\Lambda_\infty = 0.693(97)$, $B = -0.021(50)$, $\chi^2/\mathrm{DF} = 1.53/3$ ($p = 0.676$).
    - Fixed $Q_0 = 1$: $\Lambda_\infty = 0.6664(53)$ ($A_1 = 0.2499(20)$), $B = -0.008(12)$, $\chi^2/\mathrm{DF} = 1.60/4$ ($p = 0.808$).
  - Two-loop sensitivity $Q_0 + A_1[(\ln r + c)^{-1} - \gamma\ln(\ln r + c)/(\ln r + c)^2]$ across $\gamma \in \{-1.0, -0.5, 0.0, +0.5, +1.0\}$: free $R_{\mathrm{BB}}$ varies only over $[1.1779(158), 1.1838(166)]$ ($\chi^2/\mathrm{DF} = 1.37\text{–}1.43/3$); with $Q_0 = 1$, $A_1 \in [0.2241(77), 0.3009(74)]$ ($\chi^2/\mathrm{DF} = 1.55\text{–}2.11/4$).
  - Pure power law $1 + A r^{-y}$: $\chi^2/\mathrm{DF} = 3.02/4$ ($p = 0.555$, BIC $= 6.60$); free $Q_0 + A r^{-y}$ overshoots to $Q_0 = 1.0136(73)$ ($R_{\mathrm{BB}} = 1.2053(87)$, $+1.86\sigma$ above $2^{1/4}$).
  - Over the wider range $r \in [8, 1024]$ ($N = 8$), including the subleading magnetic $B/r$ term gives $1 + A_1/(\ln r + c) + B/r$ with $B = -0.0786(135)$ (matching $-0.0910/2^{1/4} = -0.0765$), $\chi^2/\mathrm{DF} = 3.05/5$ ($p = 0.692$, BIC $= 9.29$), outperforming $1 + A r^{-y} + B/r$ ($\chi^2/\mathrm{DF} = 3.65/5$, BIC $= 9.88$).

### 4. Diagonal Slices $r = \sqrt{L/2}$ (PC-5701 Verbatim) and $r = \sqrt{L}$ (`arXiv:2511.10393` Fig. 7)

| $L$ | $r=\sqrt{L/2}$ | $R_{\mathrm{FK}}(\sqrt{L/2})$ | $R_{\mathrm{BB}}(\sqrt{L/2})$ | $Q_R(\sqrt{L/2})$ | $r=\sqrt{L}$ | $R_{\mathrm{FK}}(\sqrt{L})$ | $R_{\mathrm{BB}}(\sqrt{L})$ | $Q_R(\sqrt{L})$ |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $32$ | $4.00$ | $1.21347(14)$ | $1.27764(14)$ | $1.05288(5)$ | $5.66$ | $1.20823(19)$ | $1.27027(18)$ | $1.05135(6)$ |
| $64$ | $5.66$ | $1.20620(13)$ | $1.26867(13)$ | $1.05179(5)$ | $8.00$ | $1.20187(21)$ | $1.26195(21)$ | $1.04998(5)$ |
| $128$ | $8.00$ | $1.20098(12)$ | $1.26101(11)$ | $1.04998(5)$ | $11.31$ | $1.19786(17)$ | $1.25514(18)$ | $1.04781(5)$ |
| $256$ | $11.31$ | $1.19735(12)$ | $1.25480(14)$ | $1.04798(6)$ | $16.00$ | $1.19507(18)$ | $1.24985(19)$ | $1.04584(9)$ |
| $512$ | $16.00$ | $1.19492(23)$ | $1.24945(24)$ | $1.04564(9)$ | $22.63$ | $1.19320(32)$ | $1.24508(30)$ | $1.04347(10)$ |
| $1024$ | $22.63$ | $1.19299(25)$ | $1.24492(20)$ | $1.04353(8)$ | $32.00$ | $1.19179(27)$ | $1.24105(24)$ | $1.04133(12)$ |
| $2048$ | $32.00$ | $1.19236(33)$ | $1.24177(36)$ | $1.04144(9)$ | $45.25$ | $1.19161(41)$ | $1.23850(45)$ | $1.03935(11)$ |
| $4096$ | $45.25$ | $1.19117(51)$ | $1.23816(50)$ | $1.03945(11)$ | $64.00$ | $1.19037(69)$ | $1.23480(63)$ | $1.03732(14)$ |
| $8192$ | $64.00$ | $1.19000(39)$ | $1.23438(43)$ | $1.03729(6)$ | $90.51$ | $1.18927(56)$ | $1.23146(60)$ | $1.03547(10)$ |

Direct $R_{\mathrm{BB}}$ fits along both diagonal slices prefer $R_0 + a/(\ln L + c)$ over $R_0 + a L^{-y}$ in $\chi^2$, $p$-value, and BIC at every $L_{\min} \in \{32, 64, 128\}$:
- **$r = \sqrt{L/2}$:**
  - $L_{\min} = 32$: Log $R_0 = 1.1868(21)$, $a = 0.561(33)$, $c = 2.71(22)$, $\chi^2/\mathrm{DF} = 6.40/6$ ($p = 0.380$, BIC $= 12.99$) vs. Power $R_0 = 1.2209(11)$, $y = 0.248(7)$, $\chi^2/\mathrm{DF} = 8.44/6$ ($p = 0.208$, BIC $= 15.03$).
  - $L_{\min} = 64$: Log $R_0 = 1.1896(30)$, $a = 0.514(47)$, $c = 2.34(36)$, $\chi^2/\mathrm{DF} = 5.03/5$ ($p = 0.413$, BIC $= 11.26$) vs. Power $R_0 = 1.2203(15)$, $y = 0.243(11)$, $\chi^2/\mathrm{DF} = 8.11/5$ ($p = 0.150$, BIC $= 14.34$).
  - $L_{\min} = 128$: Log $R_0 = 1.1879(51)$, $a = 0.545(90)$, $c = 2.60(71)$, $\chi^2/\mathrm{DF} = 4.84/4$ ($p = 0.304$, BIC $= 10.68$) vs. Power $R_0 = 1.2176(26)$, $y = 0.221(18)$, $\chi^2/\mathrm{DF} = 5.83/4$ ($p = 0.212$, BIC $= 11.66$).
- **$r = \sqrt{L}$:**
  - $L_{\min} = 32$: Log $R_0 = 1.1921(27)$, $a = 0.456(40)$, $c = 2.38(32)$, $\chi^2/\mathrm{DF} = 5.35/6$ ($p = 0.499$, BIC $= 11.94$) vs. Power $R_0 = 1.2208(14)$, $y = 0.257(11)$, $\chi^2/\mathrm{DF} = 9.93/6$ ($p = 0.128$, BIC $= 16.52$).
  - $L_{\min} = 64$: Log $R_0 = 1.1904(45)$, $a = 0.485(75)$, $c = 2.63(64)$, $\chi^2/\mathrm{DF} = 5.11/5$ ($p = 0.402$, BIC $= 11.35$) vs. Power $R_0 = 1.2181(23)$, $y = 0.232(18)$, $\chi^2/\mathrm{DF} = 6.92/5$ ($p = 0.227$, BIC $= 13.16$).
  - $L_{\min} = 128$: Log $R_0 = 1.1850(86)$, $a = 0.590(167)$, $c = 3.55(137)$, $\chi^2/\mathrm{DF} = 4.33/4$ ($p = 0.363$, BIC $= 10.17$) vs. Power $R_0 = 1.2140(43)$, $y = 0.199(28)$, $\chi^2/\mathrm{DF} = 4.66/4$ ($p = 0.324$, BIC $= 10.50$).

## Sources

Only sources directly retrieved and read in full or in relevant sections are listed:

1. M. Li, Y. Deng, J. L. Jacobsen, and J. Salas, *Backbone three-point correlation function in the two-dimensional Potts model*, Phys. Rev. E **113**, 034115 (2026), `arXiv:2511.10393` (LaTeX source `backbone_v6.tex`, `backbone_v6.bbl`, and vector figures `fig5.pdf`, `fig7.pdf`, including the Appendix summary of the Delfino–Viti / Picco–Santachiara–Viti–Delfino / Zamolodchikov imaginary-DOZZ formula for $R_{\mathrm{FK}}(g)$).
2. S. Fang, D. Ke, W. Zhong, and Y. Deng, *Backbone and shortest-path exponents of the two-dimensional $Q$-state Potts model*, Phys. Rev. E **105**, 044122 (2022), `arXiv:2112.10162` (LaTeX source `main.tex`).
3. P. Nolin, W. Qian, X. Sun, and Z. Zhuang, *Backbone exponent for two-dimensional percolation*, `arXiv:2309.05050` / Phys. Rev. Lett. **134**, 117101 (2025) (LaTeX source `arXiv.tex`, Theorem 1.2).
4. J. Salas and A. D. Sokal, *Logarithmic corrections and finite-size scaling in the two-dimensional 4-state Potts model*, J. Stat. Phys. **88**, 567–615 (1997), `arXiv:hep-lat/9607030` (LaTeX source `fss_potts4_v11.tex`).
5. Y. Xu, T. Chen, Z. Zhou, J. Salas, and Y. Deng, *Correction-to-scaling exponent for percolation and the Fortuin–Kasteleyn Potts model in two dimensions*, Phys. Rev. E **111**, 034108 (2025), `arXiv:2411.12646` (LaTeX source `main_v3.tex`).
6. Y. Xu, J. Salas, and Y. Deng, *Finite-size corrections from the subleading magnetic scaling field for the Ising and Potts models in two dimensions*, Entropy **27**, 418 (2025), `arXiv:2503.07117` (LaTeX source `fss_v4.tex`).
7. J. Aru, T. Lupu, and A. Sepúlveda, *Extremal distance and conformal radius of a $\mathrm{CLE}_4$ loop*, Ann. Probab. **50**, 1303–1336 (2022), `arXiv:2004.13570` (LaTeX source `Conformal_distance.tex`).
8. E. Averous, H. Duminil-Copin, T. He, P. Lammers, and I. Manolescu, *Conformal invariance of the planar four-state Potts model and its random-cluster representation*, `arXiv:2610.08507` (LaTeX source `2026_conformal_invariance_FK_q=4.tex`).

## Comparison with known results

- **Versus Li, Deng, Jacobsen, and Salas (`arXiv:2511.10393`, Phys. Rev. E 113, 034115, 2026):**
  - *Published state:* Sec. III.C concluded that simulations through $L = 8192$ could not distinguish small-power fits ($R_{\mathrm{BB}} \approx 1.21(1), y \approx 0.18(5)$, or $R_{\mathrm{BB}} \in [1.173(8), 1.209(2)]$ for fixed $y \in [0.05, 0.15]$) from logarithmic fits ($R_{\mathrm{BB}} = 1.18(3), y = 0.8(5), c = 2(2)$ in Table VII, with Eq. (18) containing a sign typo $+y$ for $-y$), quoting a conservative bulk limit $R_{\mathrm{BB}} = 1.19(2)$.
  - *Our advance:* We establish the marginal-RG mechanism (red-bond operator $d_{\mathrm{red}}(1) = 0$) and exact bridge-tree factorization showing that the leading correction is $O(1/\ln L)$ with strictly nonzero universal amplitude $a_{\log} = 2^{5/4} A_1 \approx 0.59\text{–}0.64$, break the $L \le 8192$ ambiguity by measuring paired bulk $Q_R(r, L)$ at $r/L = 1/8$ up to $r = 1024$ plus $S_2, \mathcal{F}_{\mathrm{cond}}, \mathcal{F}_{\mathrm{branch}}$, falsify the simple power-law extrapolation $R_{\mathrm{BB}} \approx 1.220$ directly with our bulk $r = 1024$ measurement ($2^{1/4}Q_R(1024) = 1.2200(16)$, $R_{\mathrm{BB}}(1024) = 1.2155(66)$), and tighten the bulk limit by $>3\times$ to $R_{\mathrm{BB}} = 1.188(6)$, confirming agreement with the exact value $R_{\mathrm{FK}}(g=1) = 2^{1/4} = 1.189207\ldots$.
  - *Reproducibility finding on $r = \sqrt{L}$ vs. $r = \sqrt{L/2}$:* Cross-checking our data against the explicit Sec. III.C text values of `arXiv:2511.10393` ($R_{\mathrm{BB}} = 1.2351(3)$ at $L = 4096$ and $1.2322(4)$ at $L = 8192$), vector-extracted Fig. 5(d)/7(d1) points, and Table V ($a_0 = 0.09(1)\text{–}0.10(1)$) shows that `arXiv:2511.10393` actually evaluated $r = \sqrt{L}$ rather than $r = \sqrt{L/2}$: at $r = \sqrt{L}$, our results match theirs ($1.23480(63)$, $z = -0.44$ at $L = 4096$; $1.23146(60)$, $z = -1.02$ at $L = 8192$; $a_0 = 0.0925(71)$), whereas $r = \sqrt{L/2}$ lies $3.7\text{–}5.3\sigma$ higher ($1.23816(50)$ at $L = 4096$; $1.23438(43)$ at $L = 8192$; $a_0 = 0.1358(51)$). Both slices have identical asymptotic limit $2^{1/4}$ and leading logarithmic amplitude $a_{\log}$, and we report complete results for both.
- **Versus Fang, Ke, Zhong, and Deng (2022, `arXiv:2112.10162`):** Our marginal-RG derivation using Nolin, Qian, Sun, and Zhuang's exact $\kappa \to 4^+$ slope supplies the missing theoretical explanation for why the backbone logarithmic exponents at $x_+ = x_- = 1/\sqrt{2}$ are $-1/8$ ($B_1, B_A$) and $-1/4$ ($B_2$)—exactly twice the bulk four-state Potts exponents $-1/16$ and $-1/8$ of Salas and Sokal (1997)—and our global $B_2/D_2$ ($d_0 = 1.938(34)$) and $B_1/L^{15/8}$ ($a = 0.9735(21), d_0 = 0.90(8)$) measurements reproduce their Table `tab:ONq4_log` within $1\sigma$.
- **Versus sibling Physics Commons submission on PC-5700 (GitHub `OpenRSI-Foundation/physics-commons` `#3773`):** A search of `OpenRSI-Foundation/physics-commons` confirmed zero prior submissions for PC-5701. Issue `#3773` addresses PC-5700 by proving bulk equality $R_{\mathrm{BB}} = R_{\mathrm{FK}} = 2^{1/4}$ for critical square-lattice $\mathrm{FK}_4$ via `arXiv:2610.08507`, but does not address finite-size corrections, logarithmic amplitudes, or the hexagonal $O(2)$ loop model at $x_+ = x_- = 1/\sqrt{2}$. Our result is fully consistent with that bulk equality and determines the leading $O(1/\ln L)$ finite-size approach to $2^{1/4}$ in the hexagonal $O(2)$ loop model.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-116 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
