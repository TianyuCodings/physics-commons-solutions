# Summary of Revisions for PC-006912 (Issue #12988)

This document summarizes how each numbered point in the reviewer's feedback on issue #12988 has been addressed in the revised `SOLUTION.md` and `verify.py`.

---

## Reviewer Point 1: Citation and Attribution to Chiang, Huang, Li, Rodina, and Weng (`arXiv:2201.07177`)

> *1. Please cite Chiang, Huang, Li, Rodina and Weng, arXiv:2201.07177, whose Eq. (107) already gives 0 <= a21/a20 <= 2.019 at alpha = 100 and whose Fig. 14 reports slightly stronger n = 4 regions, stop presenting these as new tightenings, and claim for the lower-bound proof and the n = 4 and n = 6 numbers only what goes beyond that paper.*

### Changes made:
1. **Added full citation to `arXiv:2201.07177`** in `## Sources` (Ref. 3: L.-Y. Chiang, Y.-t. Huang, W. Li, L. Rodina, and H.-C. Weng, *(Non)-projective bounds on gravitational EFT*, `arXiv:2201.07177`) and cited it throughout `## Result` (item 3), `## Claim`, `## Which open part`, `## Derivation` (Sec. 4 and Sec. 6), `## Verification` (Suite 3), and `## Comparison with known results`.
2. **Removed all claims that $n = 2$ $[0, 2.019]$ or $n = 4$ $\alpha = 100$ bounds are new tightenings.** Explicitly credited `2201.07177` Sec. 5, Eq. (5.10) [sequential Eq. (107) in arXiv v2] & Fig. 13 for already establishing $0 \le a_{2,1}/a_{2,0} \le 2.019$ at $\alpha = 100$ (and $-3.257 \le a_{2,1}/a_{2,0} \le 3$ at $\alpha = 1$), and Fig. 14 (`plots/plotC2.png`) for already establishing the slightly stronger optimal $n = 4$ $\alpha = 100$ region via the $L$-moment polytope.
3. **Strictly scoped novelty claims to what goes beyond `2201.07177`:**
   - **Exact all-$\alpha$ analytic lower-bound theorem (new, strengthened from the prior $\alpha \ge 54/11$ bound):** Proved via an explicit crossing-symmetric all-$J$ dual certificate (with exact symbolic factorizations $(x-1)(x-22)$ and $\frac{1}{2}(x-10)(x-22)$ for $x=(J-4)(J+5)$) and matching 3-spin primal witness that for **every** $\alpha \ge 0$,
     $$\min_{\alpha\text{-LSD}} \frac{a_{2,1}}{a_{2,0}} = \begin{cases} \dfrac{5(11\alpha - 54)}{33(\alpha + 1)}, & 0 \le \alpha \le \dfrac{54}{11}, \\[6pt] 0, & \alpha \ge \dfrac{54}{11}, \end{cases}$$
     which establishes that $\alpha = \frac{54}{11} \approx 4.909091$ is both necessary and sufficient for $a_{2,1}/a_{2,0} \ge 0$, reproduces $-\frac{90}{11}$ ($\alpha = 0$) and $-\frac{215}{66} \approx -3.257576$ ($\alpha = 1$), and yields the exact analytic lower exit $\alpha = 4.628778$ below `2103.12728`'s $-0.083$.
   - **$n = 4$ numbers:** Presented explicitly as 1D coordinate extrema ($[0, 4.00001]$, $[0, 6.22839]$, $[-0.14357, 0.89588]$) quantifying the 2D polygon already plotted in `2201.07177` Fig. 14, not as a new tightening.
   - **$n = 6$ numbers:** Claimed as optimal finite-$\alpha = 100$ equal-$k$ LP bounds beyond `2201.07177` (which stops at $k = 2, 4$), adding previously untabulated finite-$\alpha=100$ bounds on the individual coordinates (`[0, 6.00000]`, `[0, 16.02845]`, `[0, 22.29976]`) and slightly tightening the lower bounds of `2103.12728` Eqs. (5.42)–(5.43) (`-0.2475 -> -0.24636`, `-0.6601 -> -0.65089`) while confirming their upper bounds (`3.48039` and `15.81699`).

---

## Reviewer Point 2: One-Loop $y_S \times M_W$ Form-Factor Diagrams Joined by a Glueball Propagator

> *2. Please include, or show why they cancel, the one-loop diagrams of the light multiplet with one trilinear coupling y_S joined by a glueball propagator to one tree-level M_W vertex: by our power counting, the momentum dependence that cannot be absorbed into M_W is of order (m_S/Lambda)^2 relative to the minimal loop, larger than the mixed terms you list as leading, so the combined n = 2 formula (through a_{2,0}) and the completeness claim need updating.*

### Changes made:
1. **Explicit first-principles $D = 4 - 2\epsilon$ calculation proving they do NOT cancel** (`SOLUTION.md` Sec. 5(a); `verify.py` Suite 4a):
   - Evaluated all contributing 1-loop diagrams (two crossed triangles, 2-graviton seagull bubble, and $s$-channel off-shell graviton-exchange bubble, with $\sqrt{-g}\mathcal{L}_3$ tadpoles cancelling identically in $\mathcal{N}=1$ SUSY) for $\mathcal{M}_{\rm 1-loop}(1^-, 2^- \to \varphi_{\rm ext}(q)) = \frac{y_S m_S^*\langle 12\rangle^4}{16\pi^2 M_{\rm Pl}^2} \mathcal{F}(s)$ in $D = 4 - 2\epsilon$ ('t Hooft–Veltman $\gamma_5$), verifying $1/\epsilon$ UV-pole cancellation ($< 10^{-13}$) and exact graviton gauge invariance across two independent reference-spinor gauges ($< 10^{-13}$):
     - Complex scalar loop: $\mathcal{F}_{\rm scalar}(s) = -\frac{m_S^2}{s^2}\left(2 m_S^2 I_3(s) - 1 - \frac{s}{12 m_S^2}\right)$.
     - Majorana fermion loop: CP-even $\mathcal{F}_{\rm F,even}(s) = \frac{m_S^2}{2 s^2}\left[(4m_S^2 - s)I_3(s) - 2 + \frac{s}{3 m_S^2}\right]$ and CP-odd (Kimura–Delbourgo–Salam gravitational chiral anomaly) $\mathcal{F}_{\rm F,odd}(s) = -\frac{m_S^2}{2 s}\left(I_3(s) - \frac{1}{2 m_S^2}\right)$, obeying the exact $\mathcal{N}=1$ identity $\mathcal{F}_{\rm scalar} + \mathcal{F}_{\rm F,even} = \mathcal{F}_{\rm F,odd}$.
     - Total $\mathcal{N}=1$ chiral-multiplet form factor (constructive sum):
       $$\mathcal{F}_{\mathcal{N}=1}(s) = -\frac{m_S^2}{s}\left(I_3(s) - \frac{1}{2 m_S^2}\right),$$
       whose $s = 0$ limit $-\frac{1}{24 m_S^2}$ reproduces the exact Dijkgraaf–Vafa / BCOV genus-1 holomorphic gravitational threshold $-\frac{1}{24\cdot 16\pi^2}\frac{y_S}{m_S} S G^2$ (`hep-th/0310061`).
   - Proved that the off-shell $\bar F_S$ 1PI form factor vanishes identically, that no other 1-loop $\mathcal{O}(y_S M_{\rm tot})$ diagrams exist, and that this topology is strictly $s$-channel ($\Delta a_{n, j>0}^{(y_S M_{\rm tot})} = 0$) by $|J_z| = 4 > 0$ angular-momentum selection.
2. **Exact on-shell pole subtraction and confirmation of $\mathcal{O}((m_S/\Lambda)^2)$ power counting:**
   - Subtracted the on-shell $s = m_S^2$ residue $\mathcal{F}_{\mathcal{N}=1}(m_S^2) = -\frac{\pi^2 - 9}{18 m_S^2}$ into the physical residue $M_{\rm tot}^{\rm phys}$ (entering $\xi_{\rm phys}$).
   - Derived the non-pole momentum-dependent contribution:
     $$\Delta a_{n,0}^{(y_S M_{\rm tot})} = \frac{2\,\epsilon_{yM}}{16\pi^2 M_{\rm Pl}^4 m_S^{2n+4}}\, h_n, \qquad \epsilon_{yM} \equiv \operatorname{Re}\!\left(y_S m_S^* M_{\rm tot}^*\right) \sim \mathcal{O}(N^0)\left(\frac{m_S}{\Lambda}\right)^2,$$
     with $h_n = \frac{\pi^2 - 9}{18} - \sum_{k=0}^n c_{I_3}(k+1) = \sum_{k=n+1}^\infty c_{I_3}(k+1) > 0$, giving $h_2 = \frac{\pi^2}{18} - \frac{1105}{2016} \approx 1.96276\times 10^{-4}$ and $\kappa_{2,yM} = \frac{2 h_2}{c_{2,0}^{\{1/2\}}} = \frac{12320\pi^2}{3} - \frac{121550}{3} \approx 14.508740$ (and $\kappa_{4,yM} \approx 13.6258$, $\kappa_{6,yM} \approx 13.0228$, $\kappa_{8,yM} \approx 12.6122$). This confirms the reviewer's power counting: it is $\mathcal{O}((m_S/\Lambda)^2)$ relative to the minimal loop, strictly larger than the $\mathcal{O}((m_S/\Lambda)^4)$ mixed terms.
3. **Unitarity-complete $\mathcal{O}((m_S/\Lambda)^3)$ & $\mathcal{O}((m_S/\Lambda)^4)$ $s$-channel enumeration & optical-theorem normalization audit** (`SOLUTION.md` Sec. 5(b); `verify.py` Suite 4b–4c):
   - Verified via the exact 4D optical theorem (matching `2103.12728`'s `disc_s_f_new` to $< 10^{-10}$, including arbitrary $m_S \neq 1$) that the $J = 0$ spectral density organizes into two exact perfect squares (Channel A: $\varphi\bar\varphi + \psi_S\psi_S$, saturating Cauchy–Schwarz identically with $G_{12}^2/(\rho_0 G_{22}) = 1$; Channel B: $\varphi\varphi$).
   - Eliminated cubic Kähler terms $\bar S S^2$ via Kähler normal coordinates (shifting $y_S \to y_S - 6 c_{K3} m_S/\Lambda$, $\lambda_{WW} \to \lambda_{WW} - 2 c_{K3} M_W/\Lambda$, and $c_{\bar 2} \to c_{\bar 2} - c_{K3}^* M_K \Lambda^2$).
   - Identified the unique lowest-dimension same-helicity 4-point Kähler operator $\mathcal{O}_{\bar S^2 G^2} = \int d^4\theta\, \frac{c_{\bar 2}}{\Lambda^3 M_{\rm Pl}^2} \bar S_{\rm can}^2 G^2 + \text{h.c.}$ at **$\mathcal{O}((m_S/\Lambda)^3)$**, which absorbs the on-shell EoM-equivalent $\mathcal{O}((m_S/\Lambda)^4)$ operator $\mathcal{O}_{KW}$ via $-\frac{1}{4} D^2 S_{\rm can} = -m_S^* \bar S_{\rm can} - \frac{1}{2} y_S^* \bar S_{\rm can}^2$ into $\epsilon_{K2} = \operatorname{Re}((-c_{\bar 2} + \frac{m_S^*}{\Lambda} c_{KW}) m_S)|m_S|^2/\Lambda^3$ (exact $n=2$ coefficient $132$, correcting the prior factor-of-2 normalization).
   - Included the two accompanying unitarity-mandated $\mathcal{O}((m_S/\Lambda)^4)$ $s$-channel bubbles alongside the $WW$-bubble (corrected factor-of-2 normalization $154 \to 308$ with $\lambda_{WW}^{\rm eff} = \lambda_{WW} - y_S M_K$ from $F_S$-elimination):
     - 1-loop glueball self-energy bubble on the $S$-propagator ($|\zeta_{yM}|^2 = |y_S m_S^* M_{\rm tot}^*|^2$, $\kappa_{2,\Sigma} = 117040\frac{\pi}{\sqrt{3}} - 212212 \approx 75.077590$),
     - 1-loop mixed $y_S \times M_{\rm tot} \times \lambda_{WW}^{\rm eff*}$ bubble ($\epsilon_{yM\lambda}$, $\kappa_{2,yM\lambda} = 67144 - 36960\frac{\pi}{\sqrt{3}} \approx 105.975498$).
4. **Updated combined $n = 2$ formula, island-stability bounds, and completeness claim:**
   - **Old combined $n = 2$ formula (previous submission):**
     $$\frac{a_{2,1}}{a_{2,0}} = \frac{\frac{2}{15} + 132\,\epsilon_6}{1 + 36960\,\xi + 66\,\epsilon_{2,\text{SUSY}} + 154\,\epsilon_4 + 66\,\epsilon_6}.$$
   - **New combined $n = 2$ formula (revised submission):**
     $$\frac{a_{2,1}}{a_{2,0}} = \frac{\frac{2}{15} + 132\,\epsilon_6}{1 + 36960\,\xi_{\rm phys} + 14.50874\,\epsilon_{yM} + 132\,\epsilon_{K2} + 75.07759\,|\zeta_{yM}|^2 + 105.97550\,\epsilon_{yM\lambda} + 308\,\epsilon_{WW} + 66\,\epsilon_6}.$$
   - **Summary of old vs. new $n = 2$ denominator coefficients (normalized to $c_{2,0}^{\{1/2\}} = 1/36960$):**

     | Contribution | Order vs. minimal loop | Old `SOLUTION.md` | Revised `SOLUTION.md` | Notes |
     |---|---|---|---|---|
     | Minimal 1-loop $S$ | $1$ | $1$ | $1$ | Unchanged |
     | Tree $S$-exchange ($\xi_{\rm phys}$) | $16\pi^2 N^2 (m_S/\Lambda)^4$ | $36960\,\xi$ | $36960\,\xi_{\rm phys}$ | Absorbs on-shell $\mathcal{F}_{\mathcal{N}=1}(|m_S|^2)$ & $\delta Z$ |
     | 1-loop $y_S \times M_{\rm tot}$ ($\epsilon_{yM}$) | **$\mathcal{O}((m_S/\Lambda)^2)$** | *(omitted)* | **$14.50874\,\epsilon_{yM}$** | **New leading mixed term** ($\kappa_{2,yM} = \frac{12320\pi^2 - 121550}{3}$) |
     | $\mathcal{O}_{\bar S^2 G^2} \times K_{\rm min}$ ($\epsilon_{K2}$, absorbs $\mathcal{O}_{KW}$) | **$\mathcal{O}((m_S/\Lambda)^3)$** | $66\,\epsilon_{2,\text{SUSY}}$ (at $\mathcal{O}((m_S/\Lambda)^4)$) | **$132\,\epsilon_{K2}$** | Dimension-9 $\bar S^2 G^2$ absorbs EoM-equiv. $\mathcal{O}_{KW}$ + factor-of-2 fix |
     | 1-loop $S$ self-energy ($|\zeta_{yM}|^2$) | $\mathcal{O}((m_S/\Lambda)^4)$ | *(omitted)* | **$75.07759\,|\zeta_{yM}|^2$** | New ($\kappa_{2,\Sigma} = 117040\frac{\pi}{\sqrt{3}} - 212212$) |
     | 1-loop $y_S M_{\rm tot} \lambda_{WW}^{\rm eff*}$ ($\epsilon_{yM\lambda}$) | $\mathcal{O}((m_S/\Lambda)^4)$ | *(omitted)* | **$105.97550\,\epsilon_{yM\lambda}$** | New ($\kappa_{2,yM\lambda} = 67144 - 36960\frac{\pi}{\sqrt{3}}$) |
     | $WW$-bubble ($\epsilon_{WW}$) | $\mathcal{O}((m_S/\Lambda)^4)$ | $154\,\epsilon_4$ | **$308\,\epsilon_{WW}$** | Factor-of-2 optical-theorem fix + $\lambda_{WW}^{\rm eff} = \lambda_{WW} - y_S M_K$ |
     | $\mathcal{O}_{+-} \times K_{\rm min}$ ($\epsilon_6$) | $\mathcal{O}((m_S/\Lambda)^6)$ | $66\,\epsilon_6$ (num: $132\,\epsilon_6$) | $66\,\epsilon_6$ (num: $132\,\epsilon_6$) | Unchanged; leading $j > 0$ mixed term |

   - **Rigorous island-stability proof despite the larger $\mathcal{O}((m_S/\Lambda)^2)$ and $\mathcal{O}((m_S/\Lambda)^3)$ terms:** Proved (i) the uniform AM-GM bound $|\Delta a_{n,0}^{(y_S M_{\rm tot})}| / (a_{n,0}^{\rm tree} + a_{n,0}^{\rm min}) \le \frac{h_n}{4\pi\sqrt{c_{n,0}^{\{1/2\}}}}\,|y_S| \approx 0.003003\,|y_S|$ at $n=2$ ($0.000568\,|y_S|$ at $n=4$, $0.000115\,|y_S|$ at $n=6$) for arbitrary $M_{\rm tot}$ and $m_S/\Lambda$, (ii) the planar Hölder bound $132|\epsilon_{K2}| / (1 + 36960\,\xi_{\rm planar}) \le 6.33\times 10^{-4}\,|\tilde c_{\bar 2}|/(|\hat c_{\rm tree}|^{3/2} N^{3/2})$ at $n=2$, and (iii) the unitarity Cauchy–Schwarz lower bound $1 + \kappa_{2,yM}\epsilon_{yM} + \kappa_{2,\Sigma}|\zeta_{yM}|^2 \ge 0.29905 > 0$ at $\lambda_{WW}^{\rm eff} = 0$ (and $\ge 0.20217 > 0$, capping $a_{2,1}/a_{2,0} \le 0.6595$, jointly over arbitrary $(\zeta_{yM}, \lambda_{WW}^{\rm eff})$) even at $\xi_{\rm phys} = 0$, guaranteeing $a_{n,j}/a_{n,0}$ remains inside the $\alpha = 100$ island for all signs of $\epsilon_{yM}$ and $\epsilon_{K2}$.
   - **Updated completeness claim** (`## Claim`, `## Result`, `## Derivation` Sec. 5): Explicitly states completeness at 1-loop order $\mathcal{O}(M_{\rm Pl}^{-4})$ through $\mathcal{O}((m_S/\Lambda)^4)$ in $a_{n,0}$ and $\mathcal{O}((m_S/\Lambda)^6)$ in $a_{n, j>0}$, modulo purely local contact terms from $\hat c_4(s,t)$ and the non-pole remainder of $M_K(s)$ (both $\mathcal{O}((m_S/\Lambda)^{2n+4})$ or $16\pi^2 N^2(m_S/\Lambda)^{2n+4}$ if planar).
