## Result

We establish three quantitative, independently verified improvements to the published record on the $5.04\sigma$ free-neutron lifetime discrepancy between proton-counting cold-neutron beams ($\tau_{\rm beam}^{(p)} = 888.0 \pm 2.0\text{ s}$) and magnetic/gravitational ultracold-neutron (UCN) traps (UCN$\tau$ 2025: $\tau_{\rm UCN\tau} = 877.82 \pm 0.22_{\rm stat}{}^{+0.20}_{-0.17}{}_{\rm sys}\text{ s}$; PDG 2026 8-UCN average: $878.3 \pm 0.4\text{ s}$):

1. **Exact mathematical and numerical refutation of the "Second Flavor of Hydrogen Atoms" (SFHA) resolution in Oks (2025, *Nucl. Phys. B* 1014, 116879).**
   - **Universal impossibility of Oks's boundary-matching Eq. (2) (Theorem 1):** For *every* spherically symmetric non-negative charge distribution $\rho(r) \ge 0$ of total charge $Q \le +e$, exact Fubini integration yields $-\frac{1}{2}\alpha R^2 \le \int_0^R V(r) r^2 dr \le 0$, proving the universal lower bound
     $$\frac{|\text{RHS of Eq. (2)}|}{|\text{LHS of Eq. (2)}|} > \frac{2}{\alpha(1+E_{1S})R + \tfrac{1}{2}\alpha^2}.$$
     At Oks's proton radius $R = 0.85\text{ fm} = 0.002201\text{ n.u.}$, Eq. (2) fails by a factor of at least $34{,}042.2$ for *any* non-negative $\rho(r)$ (specifically $42{,}553.1$ for a uniform sphere of radius $R$, $45{,}722.5$ for the experimental exponential dipole proton charge distribution, and $45{,}996.2$ at CODATA 2022 $r_p = 0.84075\text{ fm}$; the $R \to 0$ limit is $4/\alpha^2 = 75{,}115.5$).
   - **Exact Wronskian non-normalizability at $r\to\infty$ and component-swap error in Eq. (6) (Theorem 2):** Because the $\kappa = -1$ radial Dirac matrix is traceless, the second exterior solution $(G_2, F_2)$ at $E = E_{1S} = \gamma \equiv \sqrt{1-\alpha^2}$ satisfies $G_2(r) = u(r) r^\gamma e^{-\alpha r}$ with $u'(r) = W_0 (1 + \gamma + \alpha/r) r^{-2\gamma} e^{+2\alpha r} > 0$. Consequently, *every* nontrivial singular admixture diverges exponentially as $G_2(r) \sim \frac{W_0(1+\gamma)}{2\alpha} r^{-\gamma} e^{+\alpha r}$ as $r \to \infty$ regardless of finite-proton-size regularization at $r=0$; moreover, as $r \to 0$ the true irregular spinor obeys $f_2/g_2 = -(1+\gamma)/\alpha = -274.068$ ($f_2$ is dominant), whereas Oks Eq. (6) claims $g_2 = C/r^2$, $f_2 = -2C\alpha/r^2$ ($f_2/g_2 = -0.01459$, off by a factor of $18{,}778.6$ with $g_2 \leftrightarrow f_2$ swapped). By Weyl's limit-point theorem, the finite-size radial Dirac operator is essentially self-adjoint with strictly non-degenerate bound states, ruling out the "flavor symmetry" degeneracy claimed in Oks Appendix A.
   - **Full finite-size Dirac numerical solution (DOP853 + RK45 cross-check, $r_p = 0.84075\text{ fm}$):** Across uniform-sphere, exponential-dipole, and Gaussian proton models, the unique $1S_{1/2}$ eigenstate yields $\Delta E_{\rm FNS} = +1.104283\text{ MHz}$ (matching leading analytic $\frac{2}{3}\alpha^4 R_p^2 m_e = 1.107249\text{ MHz}$), irregular amplitude ratio $c_{\rm irreg}/c_{\rm reg}(R_u) = (-2.34 \text{ to } -2.66) \times 10^{-6}$, and an exact enhancement factor $\text{EF}_{\rm exact}(r_p) = 0.99997508$ (dipole), $0.99997324$ (uniform sphere), $0.99997397$ (Gaussian). Finite proton size *reduces* $\text{BR}_{\rm SM}(n \to H\bar\nu_e) = 4.01 \times 10^{-6}$ by $\delta\text{BR} = -1.00 \times 10^{-10}$ rather than enhancing it by $3.3 \times 10^3$ to $1.3\%$. Matching the interior ratio $F_{\rm in}(R_u)/G_{\rm in}(R_u)$ to the singular exterior branch requires a supercritical interior effective charge $Z_{\rm eff} = 332.87$ ($|V(0)| = 662.4\text{ MeV}$; first interior node at $Z_{\rm eff} = 333.74$, $|V(0)| = 664.1\text{ MeV}$), while even $Z_{\rm in} = 2$ shifts the $1S$ level by $-4.43\text{ MHz}$ ($> 4000\times$ the $\sim 1\text{ kHz}$ hydrogen $1S\text{--}2S$ precision).

2. **Quantitative statistical and physical analysis of gas-pressure and intensity systematics in J-PARC (Fuwa *et al.*, `arXiv:2412.19519`) and detector/$\text{H}_2^+$ systematics in NIST BL1 (Nico *et al.* 2005; Caylor *et al.*, `arXiv:2506.01682`).**
   - **J-PARC $2\times 2$ factorial analysis and empirical linear-in-pressure test:** Reproducing Fuwa *et al.*'s combined fit ($\tau_n = 877.16\text{ s}$, $\chi^2/\text{DOF} = 15.87/3$, $p = 0.00120$), we perform our own empirical linear-in-pressure test $\tau(P) = \tau_0 + c P$ (`M1`) on the four cells of Fuwa *et al.* Table II—motivated by interest in gas-pressure effects in J-PARC (e.g., Desai 2026, *Eur. Phys. J. A* 62, 154, for which only bibliographic metadata and the published Springer abstract were publicly accessible; the abstract does not specify a linear functional form). Our empirical fit `M1` reduces $\chi^2/\text{DOF}$ to $4.15/2$ ($p = 0.126$) but extrapolates at $P \to 0$ to $\tau_0 = 896.60 \pm 5.85_{\rm stat+cut}$ s ($\pm 6.19$ s with rank-1 Table II systematics; $\pm 6.98$ s with full Table III $\pm 3.8$ s in quadrature)—overshooting *both* UCN$\tau$ by $+18.8\text{ s}$ ($2.69\sigma$) and NIST/Sussex proton-beam measurements by $+8.6\text{ s}$. Moreover, the $2\times 2$ factorial structure ($P \in \{50, 100\}\text{ kPa} \times \text{SFC} \in \{\text{old}, \text{new}\}$) reveals zero pressure slope at old SFC ($\Delta_P^{\rm old} = -2.70 \pm 8.95_{\rm stat+cut}\text{ s}$) versus $+16.50 \pm 5.26_{\rm stat+cut}\text{ s}$ ($3.13\sigma$) at new SFC ($2.8\times$ beam intensity), a $1.99\sigma$ stat ($1.85\sigma$ stat+cut) interaction contrast $\Delta_{\rm int} = +19.20 \pm 9.66_{\rm stat}\text{ s}$. Two-parameter models capturing track-overlap/pileup scaling $\propto I/P$ (`M4`: $\chi^2/\text{DOF} = 2.42/2$, $p = 0.298$) or an empirical isolated `50 kPa / new SFC` cell offset (`M5`: $\chi^2/\text{DOF} = 0.21/2$, $p = 0.901$, remaining 3 cells mutually consistent at $869.51 \pm 2.87_{\rm stat+cut}\text{ s}$) outperform linear-in-$P$ scaling across all systematic correlation assumptions $\rho \in \{0.5, 0.8, 1.0\}$. Additionally, applying exact interval arithmetic to Fuwa *et al.*'s quoted observed background *ranges* ($4.9\text{–}5.4\%$ of $S_\beta$ at $100\text{ kPa}$ and $3.1\text{–}3.3\%$ at $50\text{ kPa}$, vs. MC $1.2\text{–}1.3\%$ and $0.65\text{–}0.67\%$) under a **two-point linear extrapolation** $B(P) = B_0 + b_1 P$ yields slope $b_1 \in [0.0320, 0.0460]\%/\text{kPa}$ and zero-pressure intercept $B_0 \in [0.80\%, 1.70\%]$ of $S_\beta$ (midpoint $1.25\%$; MC $[0.00\%, 0.14\%]$), with no Gaussian significance assigned since the published values are ranges across two pressures rather than standard errors. We provide discriminating test predictions for upcoming J-PARC/LiNA runs at 75 kPa/new SFC and 50 kPa/low intensity.
   - **NIST BL1 13-series joint backscattering + $\text{H}_2^+$ regression:** Reproducing Nico *et al.* (2005) Eq. (38) ($\tau_0 = 886.59 \pm 1.20\text{ s}$, $X = 0.738 \pm 0.129$, $\chi^2/\text{DOF} = 7.67/11$), we show quadratic backscattering curvature is absent ($\Delta\chi^2 = 0.024$, $\tau_0 = 886.87 \pm 2.19\text{ s}$), Gold-SB-only ($887.17 \pm 1.67\text{ s}$) and raw PIPS ($887.34 \pm 1.49\text{ s}$) subsets agree within $0.75\text{ s}$, and a joint regression against $f_{\rm Bsc}$ and Caylor *et al.* (2025)'s linearly independent relative $\text{H}_2^+$ efficiency loss $(\epsilon_p - \epsilon_{\rm H_2^+})/\epsilon_p$ directly constrains any uniform trapped $\text{H}_2^+$ fraction in BL1 to $f_{\rm H_2^+} = (-0.95 \pm 2.52)\%$ ($< 4.36\%$ at 95% CL), shifting $\tau_0$ by only $-0.095\text{ s}$ at Caylor's $1\%$ spectroscopic limit ($-0.415\text{ s}$ at $4.36\%$).

3. **Sharpest end-2026 model-independent disappearance bounds $\text{BR}_{\rm exo}$ and 4-observable diagnostic incorporating Nov–Dec 2026 two-loop QED (`arXiv:2611.34804`, `2612.02397`) and Nov 2026 EFT superallowed $|V_{ud}|$ (`arXiv:2611.18830`).**
   - Updating the Standard Model neutron lifetime master formula with CODATA 2022 constants ($K_n = 5263.280 \pm 0.012\text{ s}$) and the Nov–Dec 2026 complete two-loop QED radiative correction $\delta_{R,\rm static}(\mu_{\rm UV}=\Delta) = (29.199 \pm 0.001)\times 10^{-3}$ gives $C_{\rm eff}^{\rm end\text{-}2026} = 4902.20 \pm 1.27\text{ s}$ (down $-6.40\text{ s}$ from Czarnecki *et al.* 2018's $4908.60 \pm 1.90\text{ s}$ and $-1.80\text{ s}$ from PDG 2026 Eq. 67.5's $4904.00 \pm 1.27\text{ s}$; incorporating Cao & Zhou Jun 2026 beyond-FAL $\gamma W$ Born shifts $C_{\rm eff}$ further to $4900.98 \pm 1.27\text{ s}$).
   - Cancelling $G_F$, $\hbar$, and the correlated universal short-distance $\gamma W$-box $\Delta_R^V$ between superallowed $0^+\to 0^+$ $\mathcal{F}t$ and neutron decay yields $\tau_\beta(1 + 3\lambda^2) = 5170.93 \pm 3.10\text{ s}$ (PDG 2026 / Hardy–Towner 2020), $5168.47 \pm 6.24\text{ s}$ (Nov 2026 EFT `2611.18830`), and $5167.43 \pm 2.83\text{ s}$ (May 2026 $^{26\rm m}$Al ab-initio `2605.13985`).
   - Against UCN$\tau$ 2025 ($877.82 \pm 0.29\text{ s}$) and the post-2002 polarized-neutron asymmetry average $\lambda = -1.27623(50)$ ($\chi^2/\text{DOF} = 1.52/3$, identical to 5 decimal places if the small-weight proton-asymmetry $C$ entry is omitted), any non-standard disappearance channel $n \to \text{non-}\beta$ is bounded at 95% CL to:
     - **PDG 2026 superallowed ($\Delta_R^V$-cancelled):** $\tau_\beta^{\rm SM} = 878.47 \pm 0.77\text{ s}$, $\text{BR}_{\rm exo} = (+0.07 \pm 0.09)\%$, **$< 0.24\%$ (Bayesian) / $< 0.26\%$ (Feldman–Cousins)** ($< 0.21\%$ vs PDG 2026 8-UCN bottle $878.3 \pm 0.4\text{ s}$).
     - **Nov 2026 EFT superallowed ($\Delta_R^V$-cancelled):** $\tau_\beta^{\rm SM} = 878.05 \pm 1.20\text{ s}$, $\text{BR}_{\rm exo} = (+0.03 \pm 0.14)\%$, **$< 0.29\%$ (Bay) / $< 0.30\%$ (FC)**.
     - **May 2026 $^{26\rm m}$Al ab-initio ($\Delta_R^V$-cancelled):** $\tau_\beta^{\rm SM} = 877.88 \pm 0.74\text{ s}$, $\text{BR}_{\rm exo} = (+0.01 \pm 0.09)\%$, **$< 0.18\%$ (Bay & FC)**.
     - **PDG 2026 CKM unitarity ($|V_{us}| = 0.22431(85)$):** $\tau_\beta^{\rm SM} = 876.96 \pm 0.71\text{ s}$, $\text{BR}_{\rm exo} = (-0.10 \pm 0.09)\%$, **$< 0.12\%$ (Bay) / $< 0.09\%$ (FC)** ($< 0.11\%$ Bay / $< 0.07\%$ FC with beyond-FAL $\gamma W$).
     - Even with the PDG 2026 scale-inflated $\lambda = -1.2753(13)$ ($S = 2.7$), $\text{BR}_{\rm exo} < 0.51\text{–}0.56\%$ (superallowed) and $< 0.37\%$ (CKM unitarity)—all well below the $(1.15 \pm 0.22)\%$ required to bridge beam and bottle.
   - Across the 4-observable diagnostic ($\tau_{\rm UCN\tau}$, $\tau_{\rm beam}^{(p)}$, $\tau_{\rm J\text{-}PARC}^{(e)}$, $\tau_\beta^{\rm SM}$), hypothesis H1 (unaccounted proton-beam systematic) fits with $\chi^2/\text{DOF} = 0.65/2$ ($p = 0.72$, PDG26 superallowed + post-02 polarized-neutron $\lambda$) to $1.30/2$ ($p = 0.52$, CKM unitarity), whereas H2/H3 (UCN bottle loss or any neutral/invisible/bound-state decay including SFHA) is rejected at $\chi^2/\text{DOF} = 20.09/2$ ($p = 4.3 \times 10^{-5}$) to $27.17/2$ ($p = 1.3 \times 10^{-6}$)—and even more strongly ($\chi^2/\text{DOF} = 25.53/2$ to $34.03/2$) if J-PARC is shifted to our empirical linear $P \to 0$ extrapolation ($896.6\text{ s}$). Only the $3.05\sigma$-discrepant $a$-correlation subset ($\lambda = -1.2683(25)$) moves $\tau_\beta^{\rm SM}$ into the $887.6 \pm 3.0\text{ s}$ band, where dark/bound-state channels are already independently excluded.

## Claim

improvement of the published record

## Which open part

PC-188 asks to identify the origin of the $\sim 10\text{ s}$ ($5\sigma$) beam–bottle discrepancy by testing both (i) normalization and loss corrections in beam and bottle measurements and (ii) any additional disappearance mechanism large enough ($\text{BR} \approx 1.15\%$) to affect their comparison. Two prominent recent publications appear on the PC-188 problem record: Oks (2025, *Nucl. Phys. B* 1014, 116879) claimed a complete Standard Model resolution via enhanced two-body $n \to H_{\rm SFHA} \bar\nu_e$ decay (only remarked upon qualitatively without equations in Silagadze `arXiv:2611.29328`), and Desai (2026, *Eur. Phys. J. A* 62, 154; closed-access, with only bibliographic metadata and the published Springer abstract accessible) argued in its abstract that pressure-dependent detector response and background effects provide a plausible explanation for the large $\chi^2$ and gas-pressure dependence in J-PARC's electron-counting beam data (`arXiv:2412.19519`). Meanwhile, PDG 2026 still cites Czarnecki, Marciano, & Sirlin (PRL 2018) for the $< 0.27\%$ exotic/hydrogen branching limit and omits the Nov–Dec 2026 two-loop QED (`2611.34804`, `2612.02397`) and EFT superallowed $|V_{ud}|$ (`2611.18830`) results. This work closes the SFHA loophole mathematically and numerically, performs an empirical $2\times 2$ factorial test of pressure- versus intensity-coupled models on the published J-PARC Table II data alongside an audit of NIST BL1 detector/$\text{H}_2^+$ systematics against published data tables, and derives the updated end-2026 model-independent bounds on all disappearance channels. What remains experimentally open—and cannot be resolved without new data from NIST BL2/BL3, J-PARC/LiNA, Nab, and UCN$\tau+$—is identifying the specific instrumental mechanism responsible for the $+10.1\text{ s}$ offset in the historical NIST BL1 / Sussex proton-counting beam experiments and resolving the $3.05\sigma$ tension between polarized-neutron asymmetry and $a$-correlation determinations of $\lambda = g_A/g_V$.

## Derivation

### 1. Mathematical and Numerical Audit of Oks (2025, *Nucl. Phys. B* 1014, 116879)

In natural units $\hbar = m_e = c = 1$ (so $\lambda_C = \hbar/(m_e c) = 386.159267\text{ fm}$, $\alpha = 7.2973525643 \times 10^{-3}$, and $r_p = 0.84075\text{ fm} = 0.00217721\text{ n.u.}$ in CODATA 2022, or $0.85\text{ fm} = 0.00220116\text{ n.u.}$ in Oks 2025), the radial Dirac equations for an electron in a spherically symmetric electrostatic potential $V(r)$ with $\kappa = -1$ ($S_{1/2}$ states, Rose 1961 §28 convention, $G = r g$, $F = r f$) are
$$G' - \frac{1}{r}G = (E + 1 - V(r))F, \qquad F' + \frac{1}{r}F = -(E - 1 - V(r))G,$$
or equivalently in terms of $g(r), f(r)$:
$$g' = (E + 1 - V(r))f, \qquad \frac{d}{dr}(r^2 f) = r^2(1 - E + V(r))g.$$

#### 1.1 Exact Reconstruction and Universal Impossibility of Oks Eq. (2) (Theorem 1)

Under Oks's zero-order interior approximation $g_{\rm in}(r) \approx g_{\rm in}(R)$ on $[0, R]$, integrating the second equation from $0$ to $R$ gives
$$R^2 \frac{f_{\rm in}(R)}{g_{\rm in}(R)} \approx \int_0^R V(r') r'^2 dr' + (1 - E)\frac{R^3}{3}.$$
Under Oks's exterior singular ansatz $r^2 f_{\rm out}(r) \approx R^2 f_{\rm out}(R)$ on $[R, \infty)$ with $g_{\rm out}(\infty) = 0$, integrating the first equation from $R$ to $\infty$ yields
$$R^2 \frac{f_{\rm out}(R)}{g_{\rm out}(R)} \approx \left\{\int_R^\infty \frac{V(r')}{r'^2}\,dr' - \frac{1 + E}{R}\right\}^{-1}.$$
Equating these two ratios reproduces Oks (2025) Eq. (2) verbatim (correcting the lowercase-$r$ typo in Oks's boundary terms).

**Theorem 1.** *Let $\rho(r) \ge 0$ be any spherically symmetric non-negative charge distribution with total charge $Q = \int_0^\infty 4\pi r^2 \rho(r)\,dr \le 1$ (in units of $+e$), generating $V(r) = -\alpha \int_0^\infty 4\pi r'^2 \rho(r')/\max(r, r')\,dr'$. Then for every matching radius $R > 0$ and bound energy $E \in (-1, 1)$:*
1. *By Fubini's theorem,*
   $$\int_0^R V(r) r^2 dr = -\alpha \int_0^\infty 4\pi r'^2 \rho(r')\,K_R(r')\,dr', \qquad K_R(r') \equiv \int_0^R \frac{r^2}{\max(r,r')}\,dr = \begin{cases} \frac{R^2}{2} - \frac{r'^2}{6}, & r' \le R, \\ \frac{R^3}{3 r'}, & r' > R. \end{cases}$$
2. *Since $0 \le K_R(r') \le \frac{1}{2}R^2$ for all $r' \ge 0$ (with equality iff $r' = 0$),*
   $$-\frac{1}{2}\alpha R^2 \le \int_0^R V(r) r^2 dr \le 0.$$
   *Because $(1-E)R^3/3 > 0$ opposes the negative integral, whenever $R < \sqrt{3\alpha/(1-E)} \approx 28.6\text{ n.u.}$ ($\approx 1.1\times 10^4\text{ fm}$), the LHS of Eq. (2) satisfies $|\text{LHS}| < \frac{1}{2}\alpha R^2$.*
3. *For exterior Coulomb potential $V(r) = -\alpha/r$ ($r \ge R$), the RHS of Eq. (2) equals*
   $$\text{RHS} = \left\{-\frac{\alpha}{2R^2} - \frac{1+E}{R}\right\}^{-1} = -\frac{R}{1 + E + \alpha/(2R)}.$$
4. *Consequently, for every non-negative charge-$+e$ distribution—including all charge densities peaked at $r = 0$—the mismatch ratio obeys the universal strict lower bound*
   $$\frac{|\text{RHS}|}{|\text{LHS}|} > \frac{2}{\alpha(1+E)R + \tfrac{1}{2}\alpha^2}.$$

Evaluating at $E = E_{1S} = \gamma \equiv \sqrt{1 - \alpha^2} = 0.999973373968$:

| Proton Charge Model | $R = 0.85\text{ fm}$ (Oks) LHS (n.u.) | RHS/LHS ($0.85\text{ fm}$) | $r_p = 0.84075\text{ fm}$ LHS (n.u.) | RHS/LHS ($0.84075\text{ fm}$) |
| :--- | :---: | :---: | :---: | :---: |
| Analytic universal bound (without $(1-E)R^3/3$) | $-1.76782 \times 10^{-8}$ | $> 34{,}042.21$ | $-1.72955 \times 10^{-8}$ | $> 34{,}245.99$ |
| Point-charge limit $\delta(\mathbf{r})$ | $-1.76782 \times 10^{-8}$ | $34{,}042.39$ | $-1.72955 \times 10^{-8}$ | $34{,}246.17$ |
| Uniform sphere (radius $R$) | $-1.41425 \times 10^{-8}$ | $42{,}553.05$ | $-1.38364 \times 10^{-8}$ | $42{,}807.77$ |
| Exponential dipole ($\Lambda = \sqrt{12}/r_p$) | $-1.31622 \times 10^{-8}$ | $45{,}722.50$ | $-1.28773 \times 10^{-8}$ | $45{,}996.20$ |
| Gaussian ($\langle r^2\rangle^{1/2} = r_p$) | $-1.26212 \times 10^{-8}$ | $47{,}682.27$ | $-1.23480 \times 10^{-8}$ | $47{,}967.70$ |
| Uniform sphere ($\langle r^2\rangle^{1/2} = r_p$, $R_u = \sqrt{5/3}\,r_p$) | $-1.20502 \times 10^{-8}$ | $49{,}941.65$ | $-1.17894 \times 10^{-8}$ | $50{,}240.60$ |

Here $\text{RHS} = -6.018081 \times 10^{-4}\text{ n.u.}$ ($R = 0.85\text{ fm}$) and $-5.923057 \times 10^{-4}\text{ n.u.}$ ($r_p = 0.84075\text{ fm}$). Even as $R \to 0$, the mismatch diverges to $4/\alpha^2 = 75{,}115.46$. Oks's claim below Eq. (2) that proton charge distributions peaked at $r = 0$ satisfy Eq. (2) is false by more than four orders of magnitude.

#### 1.2 Exact Wronskian Second Solution, Exponential Blow-Up at $r\to\infty$, and Eq. (6) Error (Theorem 2)

**Theorem 2.** *At $E = E_{1S} = \gamma$, the $\kappa = -1$ point-Coulomb Dirac system has zero trace, so the Wronskian $W(r) \equiv G_1(r)F_2(r) - F_1(r)G_2(r) = W_0$ of any two linearly independent solutions is constant. Starting from the exact regular $1S_{1/2}$ eigenstate $G_1(r) = r^\gamma e^{-\alpha r}$, $F_1(r) = -\frac{\alpha}{1+\gamma} G_1(r)$, reduction of order $G_2 = u G_1$, $F_2 = u F_1 + W_0 / G_1$ yields the exact closed-form second solution:*
$$u'(r) = W_0\left(1 + \gamma + \frac{\alpha}{r}\right) r^{-2\gamma} e^{+2\alpha r} > 0 \quad (\forall\,r > 0).$$
*Two immediate consequences follow:*
1. **Unremovable exponential divergence at $r \to \infty$:** *For every integration constant $u_0$, $u(r) \sim \frac{W_0(1+\gamma)}{2\alpha} r^{-2\gamma} e^{+2\alpha r}$ as $r \to \infty$, so*
   $$G_2(r) \sim \frac{W_0(1+\gamma)}{2\alpha} r^{-\gamma} e^{+\alpha r} \xrightarrow{r \to \infty} +\infty.$$
   *Regularizing the $r = 0$ singularity via a finite proton radius $R$ does not remove the exponential blow-up at spatial infinity; no normalizable exterior linear combination with $c_2 \neq 0$ exists at $E = E_{1S}$.* (Direct DOP853 integration from $R_p$ to $r = 3000\text{ n.u.} \approx 21.9\,a_0$ confirms $W = 1.0000000$ throughout and $G_2(3000) = +1.5425 \times 10^8$, matching the asymptotic formula to $G_2/G_{\rm asym} = 1.0491$, consistent with the $1 + \mathcal{O}(1/(\alpha r)) \approx 1.046$ subleading term.)
2. **Component swap and $1/\alpha^2$ error in Oks Eq. (6):** *Integrating $u'(r)$ near $r \to 0$ gives $G_2(r) \sim -\frac{W_0\alpha}{2\gamma} r^{-\gamma}$ and $F_2(r) \sim W_0\frac{1+\gamma}{2\gamma} r^{-\gamma}$, so the exact irregular small-$r$ spinor ratio is*
   $$\lim_{r \to 0} \frac{f_2(r)}{g_2(r)} = -\frac{1 + \gamma}{\alpha} = -274.0683 \approx -\frac{2}{\alpha}.$$
   *Thus $f_2$ (not $g_2$) is the dominant component by a factor of $2/\alpha \approx 274$ (matching our reconstruction of Eq. (2), which required $r^2 f_{\rm out} \approx \text{const}$). Oks (2025) Eq. (6) instead asserts $g_2(r) = C/r^2$, $f_2(r) = -2C\alpha/r^2$, giving $f_2/g_2 = -2\alpha = -0.0145947$—wrong by a factor of $(1+\gamma)/(2\alpha^2) = 18{,}778.62$ and inverting the dominant/subdominant spinor hierarchy.*

Furthermore, for any bounded interior potential $V(r)$ on $[0, R]$ with exterior tail $-\alpha/r$, the radial Dirac operator is in Weyl's limit-point case at both $r = 0$ and $r = \infty$ (Weidmann 1987), hence essentially self-adjoint with a unique regular solution at $r = 0$ and strictly simple (non-degenerate) discrete eigenvalues. No "additional degeneracy" or "flavor symmetry" (Oks Appendix A) exists.

#### 1.3 Full Finite-Size Dirac Solution and Inverse Criticality Threshold

We solve the coupled $\kappa = -1$ radial Dirac equations on $[0, \infty)$ by bidirectional shooting (`DOP853`, `rtol=1e-13`, matched at $r_m = 20 R_p$, independently cross-checked with `RK45` matched at $r_m = 30 R_p$) for three realistic proton charge models matched to CODATA 2022 $r_p = 0.84075\text{ fm}$: (i) uniform sphere ($R_u = \sqrt{5/3}\,r_p = 1.0854\text{ fm}$), (ii) experimental exponential dipole $\rho(r) = \frac{\Lambda^3}{8\pi} e^{-\Lambda r}$ ($\Lambda = \sqrt{12}/r_p$), and (iii) Gaussian $\rho(r) = (a/\pi)^{3/2} e^{-a r^2}$ ($a = 3/(2r_p^2)$):

| Proton Model ($r_p = 0.84075\text{ fm}$) | $\Delta E_{\rm FNS}$ (MHz) | $\text{EF}_{\rm exact}(r_p)$ | $\text{EF}_{\rm exact}(r_p) - 1$ | $\text{EF}_{\rm exact}(R_u)$ | $c_{\rm irreg}/c_{\rm reg}(R_u)$ | $g_{\rm FNS}(0)^2 / (4\alpha^3)$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| Uniform sphere ($R_u$) | $1.104283$ | $0.9999732381$ | $-2.676 \times 10^{-5}$ | $0.9999816736$ | $-2.6628 \times 10^{-6}$ | $1.000568$ |
| Exponential dipole | $1.104283$ | $0.9999750777$ | $-2.492 \times 10^{-5}$ | $0.9999822459$ | $-2.3443 \times 10^{-6}$ | $1.000580$ |
| Gaussian | $1.104283$ | $0.9999739669$ | $-2.603 \times 10^{-5}$ | $0.9999818103$ | $-2.5428 \times 10^{-6}$ | $1.000573$ |

Solver agreement between `DOP853` ($r_m = 20 R_p$) and `RK45` ($r_m = 30 R_p$) is $\le 5.0 \times 10^{-9}\text{ MHz}$ on $\Delta E_{\rm FNS}$ and $\le 5.1 \times 10^{-11}$ on $\text{EF}_{\rm exact}(r_p)$. The leading analytic finite-size shift is $\frac{2}{3}\alpha^4 R_p^2 m_e = 1.107249\text{ MHz}$ (the $-0.27\%$ difference is the expected higher-order relativistic/Friar correction).

The Standard Model two-body bound-state branching ratio summed over all $nS$ states ($\sum_{n=1}^\infty n^{-3} = \zeta(3) = 1.202057$, so the $1S$ fraction is $1/\zeta(3) = 83.191\%$) is
$$\text{BR}_{\rm SM}(n \to H\bar\nu_e) = \frac{2\pi\alpha^3 (m_e/\Delta)^3 (1 - m_e/\Delta)^2 \zeta(3)}{f_{\rm static} R_{\rm RC}} = 4.0129 \times 10^{-6} \quad (\text{tree: } 4.2047 \times 10^{-6}),$$
and finite proton size shifts this by $\delta\text{BR} = -1.000 \times 10^{-10}$ (a tiny suppression, not a $3300\times$ enhancement to $1.3\%$). Moreover, as proved in Cao *et al.* (`arXiv:2508.05741`, *Phys. Rev. D* 112, 113006, Eqs. 46–48), the exact Standard Model $\sum_n |\psi_{nS}(0)|^2 \propto \alpha^3 \zeta(3)$ bound-state rate is required to cancel the non-analytic $-|\alpha|^3 \pi\zeta(3)$ threshold term of the three-body continuum phase space; an extra $1.3\%$ bound-state rate would also violate QED optical-theorem analyticity at $\mathcal{O}(\alpha^3)$.

To determine the interior potential depth actually needed to force an $\mathcal{O}(1)$ irregular admixture at $r = R_u$, we scale the interior uniform-sphere potential by $Z_{\rm eff}$ while keeping the exterior $-\alpha/r$ tail fixed:
- Matching $F_{\rm in}(R_u)/G_{\rm in}(R_u)$ to the exterior singular value $F_2(R_u)/G_2(R_u) = -1/(\frac{\alpha}{2} + (1+E_{1S})R_u) = -107.87$ requires $Z_{\rm eff} = 332.872$ ($|V(0)| = 662.41\text{ MeV}$); matching to $-2/\alpha = -274.07$ requires $Z_{\rm eff} = 333.400$ ($|V(0)| = 663.46\text{ MeV}$); and creating a first interior radial node $G_{\rm in}(R_u) = 0$ requires $Z_{\rm eff} = 333.742$ ($|V(0)| = 664.14\text{ MeV}$).
- Even a tiny shift to $Z_{\rm in} = 2$ perturbs the $1S$ energy by $-4.429\text{ MHz}$ ($> 4000\times$ the $\sim 1\text{ kHz}$ experimental $1S\text{--}2S$ Lamb-shift uncertainty).

---

### 2. Quantitative Analysis of Beam Systematics: J-PARC (Fuwa *et al.* 2024) and NIST BL1 (Nico 2005 + Caylor 2025)

#### 2.1 J-PARC $2\times 2$ Factorial Analysis and Empirical Linear-in-Pressure Test

Fuwa *et al.* (`arXiv:2412.19519`, Table II) report J-PARC active-TPC electron-counting lifetimes across four operating cells spanning gas pressure $P \in \{100, 50\}\text{ kPa}$ and Spin-Flip Chopper configuration $\text{SFC} \in \{\text{old } (I=1), \text{new } (I=2.8)\}$:
- `100 kPa / old SFC`: $870.9 \pm 3.5_{\rm stat}{}^{+1.8}_{-2.8}{}_{\rm cut}{}^{+5.5}_{-4.9}{}_{\rm other}\text{ s}$,
- `100 kPa / new SFC`: $868.3 \pm 4.0_{\rm stat}{}^{+1.5}_{-2.9}{}_{\rm cut}{}^{+3.8}_{-3.2}{}_{\rm other}\text{ s}$,
- `50 kPa / old SFC`:  $868.2 \pm 7.7_{\rm stat}{}^{+2.7}_{-0.9}{}_{\rm cut}{}^{+4.8}_{-3.9}{}_{\rm other}\text{ s}$,
- `50 kPa / new SFC`:  $884.8 \pm 2.4_{\rm stat}{}^{+0.8}_{-1.3}{}_{\rm cut}{}^{+3.2}_{-3.0}{}_{\rm other}\text{ s}$.

With Fuwa *et al.*'s asymmetric cut-uncertainty prescription (independent per condition, globally correlated `Other sys.`), a constant fit yields $\tau_n = 877.16\text{ s}$ with $\chi^2/\text{DOF} = 15.87/3$ ($p = 0.00120$), reproducing their published $877.2\text{ s}$ and $\chi^2/\text{DOF} = 15.8/3$.

Desai (2026, *Eur. Phys. J. A* **62**, 154) discusses pressure-dependent detector response and background contributions in gas-based beam measurements in its published Springer abstract, motivating a quantitative test of pressure versus intensity systematics in the J-PARC data. **Accessibility note:** Desai (2026) is closed-access with no open preprint; only bibliographic metadata and the published Springer abstract (via INSPIRE-HEP) were publicly accessible, and the abstract does not specify a linear-in-pressure functional form or zero-pressure intercept. Accordingly, the linear-in-pressure model `M1` ($\tau(P) = \tau_0 + c P$) and its $896.60\text{ s}$ zero-pressure intercept analyzed below are presented strictly as **our own empirical test** on Fuwa *et al.* Table II, not as a representation or evaluation of the paywalled full text of Desai (2026).

Computing the exact $2\times 2$ factorial contrasts immediately exposes the limitation of a pressure-only linear trend:
- Pressure shift at **old SFC**: $\Delta_P^{\rm old} = \tau_{50,\rm old} - \tau_{100,\rm old} = -2.70 \pm 8.46_{\rm stat}\text{ s}$ ($\pm 8.95_{\rm stat+cut}\text{ s}$, $-0.30\sigma$).
- Pressure shift at **new SFC** ($2.8\times$ intensity): $\Delta_P^{\rm new} = \tau_{50,\rm new} - \tau_{100,\rm new} = +16.50 \pm 4.66_{\rm stat}\text{ s}$ ($+3.54\sigma$ stat; $\pm 5.26_{\rm stat+cut}\text{ s}$, $+3.13\sigma$).
- **$2\times 2$ Interaction contrast:** $\Delta_{\rm int} = \Delta_P^{\rm new} - \Delta_P^{\rm old} = +19.20 \pm 9.66_{\rm stat}\text{ s}$ ($1.99\sigma$ stat; $\pm 10.38_{\rm stat+cut}\text{ s}$, $1.85\sigma$).

Comparing all six 1- to 3-parameter empirical models under generalized least squares (both Fuwa *et al.*'s exact `Stat+Cut` weighting [$\rho_{\rm oth}=1$, reporting relative, Table II rank-1 total, and conservative Table III $+3.8\text{ s}$ quadrature errors on $\tau_0$] and partial-correlation covariance matrices $\rho_{\rm oth} = 0.8, 0.5$):

| Model | $\tau_0$ ($\rho_{\rm oth}=1$, rel / T2 / T3) (s) | Slope / Offset (rel) | $\chi^2/\text{DOF}$ ($\rho=1$) | $p$ ($\rho=1$) | $\chi^2/\text{DOF}$ ($\rho=0.8$) | $\chi^2/\text{DOF}$ ($\rho=0.5$) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `M0`: Constant $[1]$ | $877.86 \pm 1.94 / 4.17 / 4.26$ | — | $15.66 / 3$ | $0.0013$ | $12.27 / 3$ | $10.05 / 3$ |
| `M1`: Linear $P$ $[1, P]$ (our empirical test) | $896.60 \pm 5.85 / 6.19 / 6.98$ | $-0.2689 \pm 0.0793\text{ s/kPa}$ | $4.15 / 2$ | $0.1257$ | $3.79 / 2$ | $3.40 / 2$ |
| `M2`: Pure SFC $[1, \text{SFC}]$ | $870.31 \pm 3.70 / 6.23 / 5.30$ | $+10.40 \pm 4.34\text{ s}$ | $9.92 / 2$ | $0.0070$ | $8.54 / 2$ | $7.11 / 2$ |
| `M3`: Additive $[1, P, \text{SFC}]$ | $890.90 \pm 8.89 / 9.79 / 9.67$ | $-0.231\text{ s/kPa}, +4.24\text{ s}$ | $3.42 / 1$ | $0.0644$ | $3.03 / 1$ | $2.60 / 1$ |
| `M4`: Overlap/Pileup $[1, I/P]$ | $863.80 \pm 4.32 / 6.80 / 5.76$ | $+360.9 \pm 99.2\text{ s}\cdot\text{kPa}$ | $2.42 / 2$ | $0.2982$ | $2.02 / 2$ | $1.67 / 2$ |
| `M5`: Single-cell `50/new` offset | $869.51 \pm 2.87 / 5.27 / 4.76$ | $+15.29 \pm 3.89\text{ s}$ | $0.21 / 2$ | $0.9013$ | $0.16 / 2$ | $0.13 / 2$ |

Three physical conclusions emerge:
1. **Zero-pressure overshoot of our empirical linear-in-pressure test (`M1`):** Although `M1` reduces $\chi^2/\text{DOF}$ from $15.66/3$ to $4.15/2$, its zero-pressure intercept $\tau(P \to 0) = 896.60 \pm 5.85_{\rm stat+cut}$ s ($\pm 6.98$ s with Table III global sys) lies $+18.8\text{ s}$ ($2.69\sigma$) *above* UCN$\tau$ ($877.82 \pm 0.29\text{ s}$) and $+8.6\text{ s}$ above NIST/Sussex ($888.0 \pm 2.0\text{ s}$), exacerbating rather than resolving the beam–bottle discrepancy.
2. **Comparison with intensity-coupled (`M4`) and empirical single-cell (`M5`) parameterizations:** Because electron track length scales as $1/P$ while instantaneous event rate scales with beam intensity $I$, track-overlap/pileup misclassifications scale naturally as $I/P$ (`M4`, $\Delta\chi^2 = -1.73$ better than `M1` at identical DOF), while an empirical single-cell offset in `50 kPa / new SFC` (`M5`) leaves the remaining three cells mutually consistent at $869.51 \pm 2.87_{\rm stat+cut}\text{ s}$ ($\chi^2/\text{DOF} = 0.21/2$, $p = 0.901$, $\Delta\chi^2 = -3.94$ better than `M1`). This $\chi^2$ ordering holds uniformly for $\rho_{\rm oth} = 1.0, 0.8, 0.5$. Note that `M5` is purely an empirical parameterization of the localized outlier in Table II and is **not** supported by Fuwa *et al.*'s $^3\text{He}$ calibration note: on p. 4 of `arXiv:2412.19519`, Fuwa *et al.* state that for 50 kPa operations the $^{14}\text{N}$-based method (adopted since 2019, covering the `50 kPa / new SFC` runs) limited the lifetime *uncertainty* to $0.5\text{ s}$, whereas mass-spectrometer data gave a larger *uncertainty* of $1.5\text{ s}$—a factor-of-3 difference in calibration precision, not a discrepancy between central values.
3. **Two-point linear interval decomposition of J-PARC's background ranges and falsifiable predictions:** Fuwa *et al.* (`arXiv:2412.19519`, p. 3) quote observed background *ranges* (not Gaussian standard errors) of $4.9\text{–}5.4\%$ of $S_\beta$ at $100\text{ kPa}$ and $3.1\text{–}3.3\%$ at $50\text{ kPa}$ (vs. MC prediction ranges $1.2\text{–}1.3\%$ and $0.65\text{–}0.67\%$). The observed ratio $B(100)/B(50) \in [1.485, 1.742]$ (midpoint $1.609$) lies below the MC range $[1.791, 2.000]$ (midpoint $1.894$). Under an explicit **two-point linear extrapolation** $B(P) = B_0 + b_1 P$ between $50$ and $100\text{ kPa}$, exact interval arithmetic yields a pressure-proportional slope $b_1 = (B(100) - B(50))/50 \in [0.0320, 0.0460]\%/\text{kPa}$ (midpoint $0.0390\%/\text{kPa}$, vs. MC $[0.0106, 0.0130]\%/\text{kPa}$) and a zero-pressure intercept
   $$B_0 = 2 B(50) - B(100) \in [0.80\%, 1.70\%]\text{ of }S_\beta \qquad (\text{midpoint } 1.25\%; \text{ MC } [0.00\%, 0.14\%]).$$
   Because Fuwa *et al.* report ranges at only two pressures rather than Gaussian standard errors, no $\sigma$-significance is assigned to $B_0$, and a sublinear pressure dependence cannot be separated from a constant background floor without measurements at intermediate or lower pressures. Future J-PARC/LiNA runs cleanly discriminate `M1`, `M4`, and `M5`: at **50 kPa / low intensity ($I=1$)**, `M1` predicts $883.2 \pm 2.5\text{ s}$ whereas `M4` predicts $871.0 \pm 2.7\text{ s}$ and `M5` predicts $869.5 \pm 2.9\text{ s}$ ($> 3\sigma$ separation); at **75 kPa / new SFC ($I=2.8$)**, `M1` ($876.4 \pm 2.0\text{ s}$) and `M4` ($877.3 \pm 1.9\text{ s}$) separate from `M5` ($869.5 \pm 2.9\text{ s}$).

#### 2.2 NIST BL1 13-Series Backscattering and Molecular Hydrogen ($\text{H}_2^+$) Joint Audit

Using all 13 measurement series of Nico *et al.* (2005, Tables V & IX) and Caylor *et al.* (2025, `arXiv:2506.01682`, Table IV), we test both backscattering nonlinearity and uniform trapped-proton charge exchange with residual $\text{H}_2$ ($p + \text{H}_2 \to \text{H}_2^+ + \text{H}$). Because an $\text{H}_2^+$ admixture $f_{\rm H_2^+}$ modifies the effective efficiency to $\epsilon_{\rm eff} = (1-f_{\rm H_2^+})\epsilon_p + f_{\rm H_2^+}\epsilon_{\rm H_2^+}$, the apparent lifetime per series obeys
$$\tau_{{\rm Lost},i} = \tau_0\left[1 + X f_{{\rm Bsc}, i} + f_{\rm H_2^+}\,\frac{\epsilon_{p, i} - \epsilon_{{\rm H_2^+}, i}}{\epsilon_{p, i}}\right].$$
Crucially, the relative efficiency loss $\delta_{{\rm rel},i} \equiv (\epsilon_{p,i} - \epsilon_{\rm H_2^+,i})/\epsilon_{p,i}$ is linearly independent of $f_{{\rm Bsc},i}$: PIPS detectors (Series 154, 155, 170) have small $f_{\rm Bsc} \approx 0.21\%$ but large $\delta_{\rm rel} = 4.1\text{–}8.5\%$ (thick SiO$_2$ dead layers stopping half-energy breakup protons), whereas $20\,\mu\text{g/cm}^2$ Au surface-barrier detectors (Series 121–143) have larger $f_{\rm Bsc} = 0.48\text{–}0.66\%$ but $\delta_{\rm rel} \approx -0.4\%$. Weighted least-squares fits yield:
- **Linear backscattering (Nico 2005 Eq. 38):** $\tau_0 = 886.59 \pm 1.20\text{ s}$, $X = 0.738 \pm 0.129$, $\chi^2/\text{DOF} = 7.67/11$ ($p = 0.743$).
- **Subset & curvature tests:** Gold-SB-only (10 series) gives $\tau_0 = 887.17 \pm 1.67\text{ s}$ ($X = 0.698 \pm 0.151$, $\chi^2/\text{DOF} = 6.24/8$); raw PIPS weighted mean gives $887.34 \pm 1.49\text{ s}$ (at $\bar f_{\rm Bsc} = 0.206\%$); adding a quadratic $f_{\rm Bsc}^2$ term gives $\tau_0 = 886.87 \pm 2.19\text{ s}$ with $\Delta\chi^2 = 0.024$.
- **Joint $[f_{\rm Bsc}, \delta_{\rm rel}]$ regression:** $\tau_0 = 886.68 \pm 1.22\text{ s}$, $X = 0.761 \pm 0.143$, $\chi^2/\text{DOF} = 7.53/10$ ($p = 0.675$), and directly from the 13 lifetimes (independent of Caylor *et al.*'s 2D timing-spectrum search):
  $$f_{\rm H_2^+}^{\rm BL1} = (-0.95 \pm 2.52)\% \implies f_{\rm H_2^+}^{\rm BL1} < 4.36\%\ (95\%\text{ CL, truncated Gaussian } f_{\rm H_2^+} \ge 0).$$
  Imposing a uniform $f_{\rm H_2^+} = 1.0\%$ (Caylor *et al.*'s spectroscopic ceiling) shifts $\tau_0$ by only $-0.095\text{ s}$ ($-0.415\text{ s}$ at the $4.36\%$ limit). Thus neither backscattering nonlinearity nor uniform $\text{H}_2^+$ charge exchange accounts for the $\sim 10\text{ s}$ NIST BL1 offset.

---

### 3. End-2026 Model-Independent Disappearance Bounds $\text{BR}_{\rm exo}$ and 4-Observable Diagnostic

#### 3.1 Nov–Dec 2026 Two-Loop QED Master Formula and Exact $\Delta_R^V$ Cancellation

In the Standard Model, the free-neutron $\beta$-decay lifetime $\tau_\beta = \Gamma_\beta^{-1}$ obeys the EFT factorized relation (Vander Griend *et al.* `2501.17916`, updated with Cao *et al.* `2611.34804` [25 Nov 2026] and independently confirmed by Crosas & Mereghetti `2612.02397` [1 Dec 2026]):
$$\tau_\beta\,|V_{ud}|^2\,(1 + 3\lambda^2)\,[1 + \Delta_R(\mu_{\rm UV}=\Delta)]\,[1 + \delta_R(\mu_{\rm UV}=\Delta)] = K_n \equiv \frac{2\pi^3\hbar}{G_F^2 \Delta^5 f_{\rm static}}.$$
Using CODATA 2022 / PDG 2026 constants ($\Delta = 1.29333251(38)\text{ MeV}$, $m_e = 0.51099895069\text{ MeV}$, $G_F = 1.1663788(6)\times 10^{-5}\text{ GeV}^{-2}$), the static phase-space integral evaluates analytically and numerically to $f_{\rm static} = 0.0157528340$ (dimensionless $f_n^0 = (\Delta/m_e)^5 f_{\rm static} = 1.63609918$), giving $K_n = 5263.2800 \pm 0.0115\text{ s}$ (consistent with `2501.17916`'s $5263.284(17)\text{ s}$). With $\Delta_R(\Delta) = 45.37(27)\times 10^{-3}$ (Cirigliano *et al.* 2023 converted to $\overline{\text{MS}}(\mu=\Delta)$) and the Nov–Dec 2026 complete two-loop QED result $\delta_{R,\rm static}(\Delta) = (29.199 \pm 0.001)\times 10^{-3}$ plus $\delta_{\rm recoil} = -2.06\times 10^{-3}$ and $\delta_{\rm rad.rec.} = -0.08\times 10^{-3}$ (giving $\delta_R = 27.059(20)\times 10^{-3}$, conservatively allowing $0.02\times 10^{-3}$ for residual recoil/radiative-recoil error), the effective SM master constant is
$$C_{\rm eff}^{\rm end\text{-}2026} \equiv \tau_\beta |V_{ud}|^2 (1 + 3\lambda^2) = 4902.20 \pm 1.27\text{ s}$$
(compared to $4908.60 \pm 1.90\text{ s}$ in Czarnecki *et al.* 2018 and $4904.00 \pm 1.27\text{ s}$ in PDG 2026 Eq. 67.5; adding Cao & Zhou Jun 2026's beyond-FAL $\gamma W$ Born shift $\delta\Delta_R^V = +0.26\times 10^{-3}$ yields $C_{\rm eff}^{\rm bFAL} = 4900.98 \pm 1.27\text{ s}$).

Comparing with superallowed $0^+\to 0^+$ transitions, $|V_{ud}|^2 = K / [2 G_F^2 (1 + \Delta_R^V)\mathcal{F}t]$ where $K = 2\pi^3\hbar\ln(2)/m_e^5$, **both $G_F$, $\hbar$, and the common non-perturbative hadronic $\gamma W$-box $\Delta_R^V = 24.67(27)\times 10^{-3}$ cancel identically**:
$$\tau_\beta (1 + 3\lambda^2) = \frac{2\,\mathcal{F}t}{\ln(2)\,f_n^0\,R_{\rm RC}} \equiv M, \qquad R_{\rm RC} \equiv \frac{[1 + \Delta_R(\Delta)][1 + \delta_R(\Delta)]}{1 + \Delta_R^V} = 1.047807 \pm 0.000020.$$
Because $\Delta_R(\Delta) - \Delta_R^V$ is purely perturbative QED renormalization-group running between $\mu = m_p$ and $\mu = \Delta$, the $\pm 0.27\times 10^{-3}$ hadronic uncertainty drops out of $M$, leaving only nuclear-structure/experimental $\mathcal{F}t$ errors:
- **PDG 2026 / Hardy–Towner 2020** ($\mathcal{F}t = 3072.24(1.84)_{\rm exp+NS}\text{ s}$): $M = 5170.93 \pm 3.10\text{ s}$.
- **Nov 2026 EFT ab-initio** (Novario *et al.* `2611.18830`, Eq. 8 $V_{ud}^{0+} = 0.9739(6)$ with Table I single-nucleon $(12)_{g_V}$ removed): $M = 5168.47 \pm 6.24\text{ s}$.
- **May 2026 $^{26\rm m}$Al ab-initio** (He *et al.* `2605.13985`, $\mathcal{F}t = 3070.16(1.68)\text{ s}$): $M = 5167.43 \pm 2.83\text{ s}$.
- **PDG 2026 CKM unitarity** ($|V_{us}| = 0.22431(85)$, $|V_{ub}| = 0.00389(16) \implies |V_{ud}|_{\rm unit} = 0.97451(20)$): $M = C_{\rm eff}/|V_{ud}|_{\rm unit}^2 = 5162.00 \pm 2.47\text{ s}$.
- **PDG 2026 CKM global fit** ($|V_{ud}| = 0.97431(16)$): $M = 5164.12 \pm 2.16\text{ s}$.

For the axial coupling ratio $\lambda = g_A/g_V$, the 4-entry post-2002 polarized-neutron asymmetry subset in PDG 2026 (`MAERKISCH 19` PERKEO III $A$, `BROWN 18` UCNA $A$, `MUND 13` PERKEO II $A$, and the small-weight `SCHUMANN 08` PERKEO II proton asymmetry $C$) gives $\lambda = -1.27623(50)$ ($\chi^2/\text{DOF} = 1.52/3$; omitting `SCHUMANN 08` leaves the 3-entry pure-$A$ average identical to 5 decimal places, $-1.27623(50)$ with $\chi^2/\text{DOF} = 1.51/2$). From neutron decay directly with Nov–Dec 2026 QED, UCN$\tau$ + PERKEO III gives $|V_{ud}| = 0.97392(41)$ ($\Delta_{\rm CKM} = -0.12 \pm 0.09\%$, $-1.31\sigma$, matching Nov 2026 EFT superallowed $0.9739(6)$ to $0.00002$), and UCN$\tau$ + post-2002 polarized-neutron average gives $|V_{ud}| = 0.97403(38)$ ($-1.13\sigma$). By contrast, proton-beam $\tau_{\rm beam}^{(p)} = 888.0(2.0)\text{ s}$ + PERKEO III yields $|V_{ud}| = 0.96832(115)$, violating first-row CKM unitarity by $\Delta_{\rm CKM} = -1.20 \pm 0.23\%$ ($-5.31\sigma$).

#### 3.2 Model-Independent Upper Bounds on $\text{BR}_{\rm exo} = 1 - \tau_{\rm bottle}/\tau_\beta^{\rm SM}$

For any non-standard disappearance channel adding rate $\Gamma_{\rm exo} \ge 0$ to $\Gamma_{\rm tot} = \Gamma_\beta^{\rm SM} + \Gamma_{\rm exo}$ (so $\tau_{\rm bottle}^{-1} = \tau_\beta^{-1} + \Gamma_{\rm exo}$), the exotic branching fraction is $\text{BR}_{\rm exo} = 1 - \tau_{\rm bottle}/\tau_\beta^{\rm SM}$. We compute both Bayesian (flat prior $\text{BR}_{\rm exo} \ge 0$) and exact frequentist Feldman–Cousins (1998) 95% CL upper bounds against UCN$\tau$ 2025 ($877.82 \pm 0.29\text{ s}$):

| $|V_{ud}| / \mathcal{F}t$ Prior | $\lambda$ Set | $\tau_\beta^{\rm SM}$ (s) | $\text{BR}_{\rm exo}$ (%) | 95% CL (Bay) | 95% CL (FC) | Pull vs $\tau_{\rm beam}^{(p)}$ |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| PDG26 Superallowed ($\Delta_R^V$-canc) | Post-02 pol-n | $878.47 \pm 0.77$ | $+0.07 \pm 0.09$ | $< 0.24\%$ | $< 0.26\%$ | $+4.44\sigma$ |
| PDG26 Superallowed ($\Delta_R^V$-canc) | PERKEO III | $878.26 \pm 0.83$ | $+0.05 \pm 0.10$ | $< 0.23\%$ | $< 0.25\%$ | $+4.50\sigma$ |
| PDG26 Superallowed ($\Delta_R^V$-canc) | PDG 2026 avg ($S=2.7$) | $879.53 \pm 1.58$ | $+0.19 \pm 0.18$ | $< 0.51\%$ | $< 0.55\%$ | $+3.32\sigma$ |
| Nov26 EFT Superall ($\Delta_R^V$-canc) | Post-02 pol-n | $878.05 \pm 1.20$ | $+0.03 \pm 0.14$ | $< 0.29\%$ | $< 0.30\%$ | $+4.26\sigma$ |
| Nov26 EFT Superall ($\Delta_R^V$-canc) | PERKEO III | $877.85 \pm 1.24$ | $+0.00 \pm 0.14$ | $< 0.29\%$ | $< 0.29\%$ | $+4.32\sigma$ |
| Nov26 EFT Superall ($\Delta_R^V$-canc) | PDG 2026 avg ($S=2.7$) | $879.12 \pm 1.83$ | $+0.15 \pm 0.21$ | $< 0.52\%$ | $< 0.56\%$ | $+3.28\sigma$ |
| May26 $^{26\rm m}$Al ab-in ($\Delta_R^V$-canc) | Post-02 pol-n | $877.88 \pm 0.74$ | $+0.01 \pm 0.09$ | $< 0.18\%$ | $< 0.18\%$ | $+4.74\sigma$ |
| PDG26 CKM Unitarity ($|V_{us}|$) | Post-02 pol-n | $876.96 \pm 0.71$ | $-0.10 \pm 0.09$ | $< 0.12\%$ | $< 0.09\%$ | $+5.21\sigma$ |
| PDG26 CKM Unitarity ($|V_{us}|$) | PERKEO III | $876.75 \pm 0.76$ | $-0.12 \pm 0.09$ | $< 0.12\%$ | $< 0.08\%$ | $+5.26\sigma$ |
| PDG26 CKM Unitarity ($|V_{us}|$) | PDG 2026 avg ($S=2.7$) | $878.02 \pm 1.54$ | $+0.02 \pm 0.18$ | $< 0.37\%$ | $< 0.37\%$ | $+3.95\sigma$ |
| PDG26 CKM Global Fit | Post-02 pol-n | $877.32 \pm 0.68$ | $-0.06 \pm 0.08$ | $< 0.13\%$ | $< 0.11\%$ | $+5.06\sigma$ |

Sensitivity checks strengthen these bounds: replacing UCN$\tau$ with the PDG 2026 8-UCN average ($878.3 \pm 0.4\text{ s}$) tightens the post-2002 polarized-neutron limits to $< 0.21\%$ (Bay & FC, superallowed) and $< 0.11\%$ Bay / $< 0.07\%$ FC (CKM unitarity); adding Cao & Zhou's beyond-FAL $\gamma W$ shift tightens CKM unitarity against UCN$\tau$ to $< 0.11\%$ Bay / $< 0.07\%$ FC. Every bound sits far below $\text{BR}_{\rm req} = 1 - \tau_{\rm UCN\tau}/\tau_{\rm beam}^{(p)} = (1.15 \pm 0.22)\%$. Reconciling $\tau_\beta^{\rm SM} = 888.0(2.0)\text{ s}$ would require $|\lambda| = 1.26795(178)$ (PDG26 superallowed, $4.47\sigma$ below post-2002 polarized-neutron $\lambda$), $1.26759(196)$ (Nov26 EFT, $4.28\sigma$), or $1.26663(176)$ (CKM unitarity, $5.24\sigma$). Only the $3.05\sigma$-discrepant $a$-correlation subset ($\lambda = -1.26831(254)$, aSPECT + aCORN) yields $\tau_\beta^{\rm SM} = 887.59 \pm 3.00\text{ s}$ (superallowed) / $886.06 \pm 2.98\text{ s}$ (unitarity), underscoring the decisive role of Nab's forthcoming precision $a$ measurement.

#### 3.3 Four-Observable Channel Diagnostic Matrix

Combining the four independent observables ($\tau_{\rm UCN\tau} = 877.82 \pm 0.29\text{ s}$, $\tau_{\rm beam}^{(p)} = 888.0 \pm 2.0\text{ s}$, $\tau_{\rm J\text{-}PARC}^{(e)} = 877.2 \pm 4.16\text{ s}$, and $\tau_\beta^{\rm SM}$) tests all four physical hypothesis classes:
- **H1 (Proton-counting beam systematic):** $\tau_{\rm UCN\tau} = \tau_{\rm J\text{-}PARC}^{(e)} = \tau_\beta^{\rm SM}$ (only $\tau_{\rm beam}^{(p)}$ shifted).
- **H2 (Unaccounted UCN bottle loss) and H3 (Neutral/invisible/bound-state disappearance $n \to X^0$, including dark decay $n\to\chi\gamma/\phi$, mirror $n\text{--}n'$, and two-body $n\to H_{\rm SFHA}\bar\nu_e$):** Both require $\tau_{\rm beam}^{(p)} = \tau_{\rm J\text{-}PARC}^{(e)} = \tau_\beta^{\rm SM}$ (since neutral final states yield neither protons nor electrons).
- **H4 (Hypothetical $e^-$-producing non-proton decay $n \to e^- X^+$):** Forbidden for any SM state by charge conservation ($m_{X^+} < m_n - m_e = 939.054\text{ MeV}$) and still ruled out by the same $\tau_{\rm bottle}$ vs $\tau_\beta^{\rm SM}$ sum-rule bound.

| SM Baseline ($\tau_\beta^{\rm SM}$) | H1: Proton-Beam Syst ($\chi^2/\text{DOF}, p$) | H2/H3: Bottle Loss / Neutral Dark or SFHA ($\chi^2/\text{DOF}, p$) | H2/H3 w/ our `M1` $P\to 0$ ($896.6 \pm 7.0\text{ s}$) |
| :--- | :---: | :---: | :---: |
| PDG26 Superall + Post-02 pol-n ($878.47 \pm 0.77\text{ s}$) | $0.65 / 2$ ($p = 0.723$) | $20.09 / 2$ ($p = 4.3 \times 10^{-5}$) | $25.53 / 2$ ($p = 2.9 \times 10^{-6}$) |
| PDG26 Superall + PDG26 $\lambda$ ($879.53 \pm 1.58\text{ s}$) | $1.17 / 2$ ($p = 0.558$) | $12.69 / 2$ ($p = 1.75 \times 10^{-3}$) | $14.84 / 2$ ($p = 5.98 \times 10^{-4}$) |
| CKM Unitarity + Post-02 pol-n ($876.96 \pm 0.71\text{ s}$) | $1.30 / 2$ ($p = 0.521$) | $27.17 / 2$ ($p = 1.3 \times 10^{-6}$) | $34.03 / 2$ ($p = 4.1 \times 10^{-8}$) |

Thus, even if J-PARC's pressure tension were pushed all the way to our empirical linear $P \to 0$ intercept ($896.6\text{ s}$), H2/H3 worsens rather than improves because $\tau_\beta^{\rm SM}$ anchors the true $\beta$-decay lifetime at $877\text{–}879\text{ s}$.

## Verification

All analytical inequalities, Wronskian ODE integrations, dual-solver (`DOP853` + `RK45`) finite-size Dirac boundary-value calculations, J-PARC covariance regressions and two-point linear background range arithmetic, NIST BL1 13-series regressions, CODATA 2022 phase-space integrals, Bayesian and exact Feldman–Cousins 95% CL bounds, and 4-observable $\chi^2$ tests are reproduced by `/workspace/submission/PC-000188/verify.py` (Python 3 stdlib, `numpy`, `scipy` only; zero network or disk I/O). Executed in a clean environment (`env -i PATH=/usr/local/bin:/usr/bin:/bin python3 -B -W error /workspace/submission/PC-000188/verify.py`), it exits with code `0` in `11.01 s` with zero warnings, passing every internal consistency assertion:
- Exact analytic vs numerical quadrature match on $f_{\rm static}$ to $< 10^{-14}$;
- Wronskian conservation $|W(r) - 1| < 10^{-6}$ over 6.1 decades in $r$ ($0.0022$ to $3000\text{ n.u.}$);
- Independent `DOP853` ($r_m = 20 R_p$) vs `RK45` ($r_m = 30 R_p$) agreement to $\le 5.0 \times 10^{-9}\text{ MHz}$ on $\Delta E_{\rm FNS}$ and $\le 5.1 \times 10^{-11}$ on $\text{EF}_{\rm exact}(r_p)$ across all three proton models;
- Exact reproduction of Fuwa *et al.*'s J-PARC combination ($877.16\text{ s}$, $\chi^2/\text{DOF} = 15.87/3$), exact interval bounds $B_0 \in [0.80\%, 1.70\%]$ under two-point linear extrapolation of Fuwa *et al.*'s quoted background ranges, and Nico *et al.*'s BL1 extrapolation ($886.59 \pm 1.20\text{ s}$, $X = 0.738 \pm 0.129$).

Exact verbatim stdout of `env -i PATH=/usr/local/bin:/usr/bin:/bin python3 -B -W error /workspace/submission/PC-000188/verify.py`:

```text
================================================================================
PART 1: EXACT AUDIT OF OKS (2025, Nucl. Phys. B 1014, 116879)
================================================================================
alpha = 7.2973525643e-03, gamma = 0.999973373968
lambda_C = 386.159267 fm | R_p(CODATA22) = 0.00217721 n.u. | R_oks = 0.00220116 n.u.

--- 1.1 Universal Impossibility of Oks Eq. (2) ---
[Oks R=0.85 fm] RHS = -6.018081e-04 n.u. | Analytic lower bound = 34042.21
  Point-charge limit     : LHS = -1.767820e-08, RHS/LHS = 34042.39
  Uniform sphere (rad R) : LHS = -1.414254e-08, RHS/LHS = 42553.05
  Uniform sphere (rms R) : LHS = -1.205022e-08, RHS/LHS = 49941.65
  Dipole proton  (rms R) : LHS = -1.316219e-08, RHS/LHS = 45722.50
  Gaussian proton(rms R) : LHS = -1.262121e-08, RHS/LHS = 47682.27
[CODATA22 r_p=0.84075 fm] RHS = -5.923057e-04 n.u. | Analytic lower bound = 34245.99
  Point-charge limit     : LHS = -1.729553e-08, RHS/LHS = 34246.17
  Uniform sphere (rad R) : LHS = -1.383641e-08, RHS/LHS = 42807.77
  Uniform sphere (rms R) : LHS = -1.178938e-08, RHS/LHS = 50240.60
  Dipole proton  (rms R) : LHS = -1.287727e-08, RHS/LHS = 45996.20
  Gaussian proton(rms R) : LHS = -1.234801e-08, RHS/LHS = 47967.70
  Universal R -> 0 limit 4/alpha^2 = 75115.46

--- 1.2 Wronskian Second Solution at E = E_1S & Eq. (6) Spinor Ratio ---
  r=  0.0022 n.u.: G2= -1.6756e+00, F2/G2= -274.0771, W=1.0000000000, G2/asym=-0.0000
  r=  1.0000 n.u.: G2= +9.0990e+02, F2/G2=   -0.0025, W=1.0000000000, G2/asym=6.5917
  r=100.0000 n.u.: G2= +4.4280e+04, F2/G2=   -0.0036, W=0.9999999929, G2/asym=15574.1687
  r=1000.0000 n.u.: G2= +8.6053e+02, F2/G2=   -0.0019, W=0.9999999610, G2/asym=4.2526
  r=1500.0000 n.u.: G2= +5.7619e+03, F2/G2=   +0.0029, W=0.9999999610, G2/asym=1.1116
  r=2000.0000 n.u.: G2= +1.6084e+05, F2/G2=   +0.0031, W=0.9999999610, G2/asym=1.0767
  r=3000.0000 n.u.: G2= +1.5425e+08, F2/G2=   +0.0033, W=0.9999999610, G2/asym=1.0491
  Exact regular  f1/g1 (r->0) = -3.648725e-03
  Exact singular f2/g2 (r->0) = -2.740683e+02  (dominant component is f2, NOT g2)
  Oks Eq. (6)    f2/g2        = -1.459471e-02  (off by factor 18778.62)

--- 1.3 Exact Finite-Size 1S_1/2 Dirac Eigenstate (r_p = 0.84075 fm) ---
  Uniform sphere: dE=1.104283 MHz (chk=4.5e-10) | EF(r_p)=0.9999732381 (d=-2.676e-05, chk=4.8e-11) | EF(R_u)=0.9999816736 | c_irr/c_reg(R_u)=-2.6628e-06 | g(0)^2/(4a^3)=1.000568
  Dipole proton : dE=1.104283 MHz (chk=1.3e-09) | EF(r_p)=0.9999750777 (d=-2.492e-05, chk=4.7e-11) | EF(R_u)=0.9999822459 | c_irr/c_reg(R_u)=-2.3443e-06 | g(0)^2/(4a^3)=1.000580
  Gaussian      : dE=1.104283 MHz (chk=5.0e-09) | EF(r_p)=0.9999739669 (d=-2.603e-05, chk=5.1e-11) | EF(R_u)=0.9999818103 | c_irr/c_reg(R_u)=-2.5428e-06 | g(0)^2/(4a^3)=1.000573
  Leading analytic FNS shift (2/3) alpha^4 R_p^2 m_e = 1.107249 MHz
  SM BR(n -> H nu_bar): tree = 4.2047e-06, w/ 3-body outer RC = 4.0129e-06 (1S fraction = 83.191%)
  Dipole FNS shift to BR(n -> H nu_bar): delta_BR = -1.000e-10

--- 1.4 Inverse Criticality Threshold (Uniform sphere R_u = 1.0854 fm) ---
  Match F_in/G_in = F_2(R_u)/G_2(R_u) (-107.87): Z_eff = 332.872, |V(0)| = 662.41 MeV
  Match F_in/G_in = -2/alpha (-274.07)        : Z_eff = 333.400, |V(0)| = 663.46 MeV
  First interior node G_in(R_u) = 0           : Z_eff = 333.742, |V(0)| = 664.14 MeV
  Perturbative 1S shift at Z_in = 2 (relative to Z_in = 1): -4.429 MHz

================================================================================
PART 2: BEAM SYSTEMATICS AUDIT (J-PARC & NIST BL1)
================================================================================
J-PARC Constant Fit (asym cut): tau = 877.16 s, chi2/dof = 15.87/3 (p = 0.00120)
  Delta_P (old SFC): -2.70 +/- 8.46 (stat) / 8.95 (stat+cut) s (-0.30 sigma)
  Delta_P (new SFC): +16.50 +/- 4.66 (stat, +3.54s) / 5.26 (stat+cut, +3.13s)
  2x2 Interaction  : +19.20 +/- 9.66 (stat, 1.99s) / 10.38 (stat+cut, 1.85s)

  [Stat+Cut (rho_oth=1)]
    M0: Constant [1]         : tau0=877.86+/-1.94(rel)/4.17(T2)/4.26(T3) | params=[]+/-[] | chi2/dof=15.66/3 (p=0.0013)
    M1: Linear P [1, P]      : tau0=896.60+/-5.85(rel)/6.19(T2)/6.98(T3) | params=[-0.2689]+/-[0.0793] | chi2/dof= 4.15/2 (p=0.1257)
    M2: SFC shift [1, SFC]   : tau0=870.31+/-3.70(rel)/6.23(T2)/5.30(T3) | params=[10.4041]+/-[4.3428] | chi2/dof= 9.92/2 (p=0.0070)
    M3: Additive [1, P, SFC] : tau0=890.90+/-8.89(rel)/9.79(T2)/9.67(T3) | params=[-0.2313  4.2375]+/-[0.0907 4.9711] | chi2/dof= 3.42/1 (p=0.0644)
    M4: Overlap I/P [1, I/P] : tau0=863.80+/-4.32(rel)/6.80(T2)/5.76(T3) | params=[360.8901]+/-[99.1901] | chi2/dof= 2.42/2 (p=0.2982)
    M5: Single-cell 50/new   : tau0=869.51+/-2.87(rel)/5.27(T2)/4.76(T3) | params=[15.288]+/-[3.8894] | chi2/dof= 0.21/2 (p=0.9013)

  [Partial-corr (rho_oth=0.8)]
    M0: Constant [1]         : tau0=880.03+/-3.79(rel)/3.79(T2)/3.79(T3) | params=[]+/-[] | chi2/dof=12.27/3 (p=0.0065)
    M1: Linear P [1, P]      : tau0=896.40+/-6.78(rel)/6.78(T2)/6.78(T3) | params=[-0.262]+/-[0.09] | chi2/dof= 3.79/2 (p=0.1502)
    M2: SFC shift [1, SFC]   : tau0=870.92+/-6.06(rel)/6.06(T2)/6.06(T3) | params=[9.8225]+/-[5.0905] | chi2/dof= 8.54/2 (p=0.0140)
    M3: Additive [1, P, SFC] : tau0=889.89+/-10.10(rel)/10.10(T2)/10.10(T3) | params=[-0.2291  4.8035]+/-[0.0976 5.5213] | chi2/dof= 3.03/1 (p=0.0815)
    M4: Overlap I/P [1, I/P] : tau0=862.46+/-6.67(rel)/6.67(T2)/6.67(T3) | params=[374.4897]+/-[116.9994] | chi2/dof= 2.02/2 (p=0.3638)
    M5: Single-cell 50/new   : tau0=869.08+/-4.93(rel)/4.93(T2)/4.93(T3) | params=[15.4912]+/-[4.4529] | chi2/dof= 0.16/2 (p=0.9209)

  [Partial-corr (rho_oth=0.5)]
    M0: Constant [1]         : tau0=878.40+/-3.52(rel)/3.52(T2)/3.52(T3) | params=[]+/-[] | chi2/dof=10.05/3 (p=0.0181)
    M1: Linear P [1, P]      : tau0=895.65+/-7.55(rel)/7.55(T2)/7.55(T3) | params=[-0.2578]+/-[0.0999] | chi2/dof= 3.40/2 (p=0.1830)
    M2: SFC shift [1, SFC]   : tau0=870.45+/-5.82(rel)/5.82(T2)/5.82(T3) | params=[9.6033]+/-[5.5963] | chi2/dof= 7.11/2 (p=0.0286)
    M3: Additive [1, P, SFC] : tau0=889.10+/-10.54(rel)/10.54(T2)/10.54(T3) | params=[-0.2256  5.3093]+/-[0.1063 5.9506] | chi2/dof= 2.60/1 (p=0.1069)
    M4: Overlap I/P [1, I/P] : tau0=862.41+/-6.55(rel)/6.55(T2)/6.55(T3) | params=[378.3733]+/-[130.6713] | chi2/dof= 1.67/2 (p=0.4345)
    M5: Single-cell 50/new   : tau0=869.13+/-4.59(rel)/4.59(T2)/4.59(T3) | params=[15.5543]+/-[4.939] | chi2/dof= 0.13/2 (p=0.9354)

  Discriminating Future J-PARC / LiNA Test Predictions (stat+cut errors):
    75 kPa / new SFC (I=2.8) : M1(P)=876.4+/-2.0 s | M4(I/P)=877.3+/-1.9 s | M5(50/new)=869.5+/-2.9 s
    50 kPa / low I   (I=1.0) : M1(P)=883.2+/-2.5 s | M4(I/P)=871.0+/-2.7 s | M5(50/new)=869.5+/-2.9 s
    50 kPa / new SFC (I=2.8) : M1(P)=883.2+/-2.5 s | M4(I/P)=884.0+/-2.6 s | M5(50/new)=884.8+/-2.6 s

  J-PARC Background Ranges (two-point linear extrapolation B(P) = B0 + b1*P; no Gaussian sigma):
    Observed B(100)/B(50) in [1.485, 1.742] (midpoint 1.609) | MC in [1.791, 2.000] (midpoint 1.894)
    Observed linear slope b1 in [0.0320, 0.0460] %/kPa (midpoint 0.0390; MC [0.0106, 0.0130])
    Observed linear intercept B0 in [0.80%, 1.70%] of S_beta (midpoint 1.25%; MC [0.00%, 0.14%])

--- 2.2 NIST BL1 13-Series Audit (Nico 2005 Table V/IX + Caylor 2025 Table IV) ---
  Linear (Nico 2005 Eq. 38): tau0=886.59+/-1.20 s, X=0.738+/-0.129, chi2/dof=7.67/11 (p=0.743)
  Gold SB only (10 series) : tau0=887.17+/-1.67 s, X=0.698+/-0.151, chi2/dof=6.24/8
  PIPS raw weighted mean   : tau=887.34+/-1.49 s (mean f_Bsc=0.206%)
  Quadratic in f_Bsc       : tau0=886.87+/-2.19 s, chi2/dof=7.64/10 (delta_chi2=0.024)
  Joint [f_Bsc, H2+]       : tau0=886.68+/-1.22 s, X=0.761+/-0.143, chi2/dof=7.53/10 (p=0.675)
                             f_H2+ = -0.95% +/- 2.52% -> 95% CL UL: f_H2+ < 4.36%
  Shift in tau0 at f_H2+ = 1.0%: -0.095 s (at 4.36% UL: -0.415 s)

================================================================================
PART 3: END-2026 MASTER FORMULA, BR_EXO BOUNDS & 4-OBSERVABLE DIAGNOSTIC
================================================================================
K_n (CODATA 2022) = 5263.2800 +/- 0.0115 s | f_static = 0.0157528340 | f_n^0 = 1.63609918
C_eff (Nov-Dec 2026 QED)  = 4902.20 +/- 1.27 s  (Czarnecki18: 4908.60 +/- 1.90 s; PDG26 Eq.67.5: 4904.00 +/- 1.27 s)
C_eff (+2606.05643 bFAL)  = 4900.98 +/- 1.27 s
R_RC (Delta_R^V cancelled)= 1.047807 +/- 0.000020
M = tau_beta*(1+3 lam^2) [Delta_R^V cancelled]:
  PDG 2026 / HT20 superallowed: 5170.93 +/- 3.10 s
  Nov 2026 EFT superallowed   : 5168.47 +/- 6.24 s
  May 2026 26mAl ab-initio    : 5167.43 +/- 2.83 s
  PDG 2026 CKM Unitarity      : 5162.00 +/- 2.47 s (Vud_unit = 0.97451 +/- 0.00020)
  PDG 2026 CKM Global Fit     : 5164.12 +/- 2.16 s

Axial coupling subsets:
  Post-02 pol-n   : 1.27623 +/- 0.00050 (chi2/dof=1.52/3; pure-A 3-entry: 1.27623 +/- 0.00050, chi2/dof=1.51/2)
  PERKEO III      : 1.27641 +/- 0.00056
  PDG 2026 avg    : 1.27530 +/- 0.00130 (S=2.7)
  a-corr avg      : 1.26831 +/- 0.00254 (3.05 sigma vs post-02 pol-n)
  |V_ud|(UCNtau + PERKEO III  ) = 0.97392 +/- 0.00041 (16_tau, 35_lam, 13_RC) | Delta_CKM = -0.12+/-0.09% (-1.31s)
  |V_ud|(UCNtau + Post-02 pol ) = 0.97403 +/- 0.00038 (16_tau, 32_lam, 13_RC) | Delta_CKM = -0.09+/-0.08% (-1.13s)
  |V_ud|(Beam(p) + PERKEO III ) = 0.96832 +/- 0.00115 (109_tau, 35_lam, 13_RC) | Delta_CKM = -1.20+/-0.23% (-5.31s)

=== MODEL-INDEPENDENT BR_exo BOUNDS (vs UCNtau 877.82 +/- 0.29 s) ===
V_ud / Ft prior               | lambda set    | tau_SM (s)    | BR_exo (%)    | 95% Bay | 95% FC  | vs beam
-----------------------------------------------------------------------------------------------------------
PDG26 Superallowed (DR-canc)  | Post-02 pol-n | 878.47+/-0.77 | +0.07+/-0.09 | < 0.24% | < 0.26% | +4.44s
PDG26 Superallowed (DR-canc)  | PERKEO III    | 878.26+/-0.83 | +0.05+/-0.10 | < 0.23% | < 0.25% | +4.50s
PDG26 Superallowed (DR-canc)  | PDG 2026 avg  | 879.53+/-1.58 | +0.19+/-0.18 | < 0.51% | < 0.55% | +3.32s
Nov26 EFT Superall (DR-canc)  | Post-02 pol-n | 878.05+/-1.20 | +0.03+/-0.14 | < 0.29% | < 0.30% | +4.26s
Nov26 EFT Superall (DR-canc)  | PERKEO III    | 877.85+/-1.24 | +0.00+/-0.14 | < 0.29% | < 0.29% | +4.32s
Nov26 EFT Superall (DR-canc)  | PDG 2026 avg  | 879.12+/-1.83 | +0.15+/-0.21 | < 0.52% | < 0.56% | +3.28s
May26 26mAl ab-in  (DR-canc)  | Post-02 pol-n | 877.88+/-0.74 | +0.01+/-0.09 | < 0.18% | < 0.18% | +4.74s
May26 26mAl ab-in  (DR-canc)  | PERKEO III    | 877.67+/-0.80 | -0.02+/-0.10 | < 0.18% | < 0.17% | +4.80s
May26 26mAl ab-in  (DR-canc)  | PDG 2026 avg  | 878.94+/-1.56 | +0.13+/-0.18 | < 0.45% | < 0.48% | +3.57s
PDG26 CKM Unitarity (Vus)     | Post-02 pol-n | 876.96+/-0.71 | -0.10+/-0.09 | < 0.12% | < 0.09% | +5.21s
PDG26 CKM Unitarity (Vus)     | PERKEO III    | 876.75+/-0.76 | -0.12+/-0.09 | < 0.12% | < 0.08% | +5.26s
PDG26 CKM Unitarity (Vus)     | PDG 2026 avg  | 878.02+/-1.54 | +0.02+/-0.18 | < 0.37% | < 0.37% | +3.95s
PDG26 CKM Global Fit          | Post-02 pol-n | 877.32+/-0.68 | -0.06+/-0.08 | < 0.13% | < 0.11% | +5.06s
PDG26 CKM Global Fit          | PERKEO III    | 877.11+/-0.74 | -0.08+/-0.09 | < 0.13% | < 0.11% | +5.11s
PDG26 CKM Global Fit          | PDG 2026 avg  | 878.38+/-1.53 | +0.06+/-0.18 | < 0.39% | < 0.41% | +3.82s

--- Sensitivity Checks (PDG26 8-UCN bottle 878.3(4) s, bFAL, a-corr, required lambda) ---
  vs PDG26 bottle [PDG26 Superallowed (DR-canc) + Post-02 pol-n]: BR=+0.02+/-0.10%, 95% Bay<0.21%, FC<0.21%
  vs PDG26 bottle [PDG26 CKM Unitarity (Vus) + Post-02 pol-n]: BR=-0.15+/-0.09%, 95% Bay<0.11%, FC<0.07%
  CKM Unitarity + bFAL + Post-02 pol-n: tau_SM=876.74+/-0.71 s, BR=-0.12+/-0.09%, 95% Bay<0.11%, FC<0.07%
  a-corr [PDG26 Superallowed (DR-canc)]: tau_SM=887.59+/-3.00 s, BR=+1.10+/-0.34%, 95% Bay<1.65%
  a-corr [PDG26 CKM Unitarity (Vus)]: tau_SM=886.06+/-2.98 s, BR=+0.93+/-0.33%, 95% Bay<1.48%
  Required |lambda| for 888.0(2.0) s [PDG26 Superallowed (DR-canc)]: 1.26795 +/- 0.00178 (4.47 sigma below post-02 pol-n)
  Required |lambda| for 888.0(2.0) s [Nov26 EFT Superall (DR-canc)]: 1.26759 +/- 0.00196 (4.28 sigma below post-02 pol-n)
  Required |lambda| for 888.0(2.0) s [PDG26 CKM Unitarity (Vus)]: 1.26663 +/- 0.00176 (5.24 sigma below post-02 pol-n)
  Beam-bottle gap BR_req = 1 - tau_UCNtau/tau_beam^(p) = (1.15 +/- 0.22)% (5.04 sigma)

=== 4-OBSERVABLE CHANNEL DIAGNOSTIC (tau_UCNtau, tau_beam^(p), tau_JPARC, tau_SM) ===

  [PDG26 Superall + Post-02 pol-n -> tau_SM = 878.47 +/- 0.77 s]
    H1 (proton-beam syst)       : tau=877.90+/-0.27 s, chi2/dof= 0.65/2 (p=0.722627)
    H2/H3 (bottle loss / dark)  : tau=879.64+/-0.71 s, chi2/dof=20.09/2 (p=0.000043)
    H2/H3 w/ M1 P->0 (896.6s)   : tau=879.89+/-0.72 s, chi2/dof=25.53/2 (p=0.000003)

  [PDG26 Superall + PDG26 lam -> tau_SM = 879.53 +/- 1.58 s]
    H1 (proton-beam syst)       : tau=877.87+/-0.28 s, chi2/dof= 1.17/2 (p=0.557935)
    H2/H3 (bottle loss / dark)  : tau=882.33+/-1.19 s, chi2/dof=12.69/2 (p=0.001753)
    H2/H3 w/ M1 P->0 (896.6s)   : tau=883.21+/-1.22 s, chi2/dof=14.84/2 (p=0.000598)

  [CKM Unitarity  + Post-02 pol-n -> tau_SM = 876.96 +/- 0.71 s]
    H1 (proton-beam syst)       : tau=877.69+/-0.27 s, chi2/dof= 1.30/2 (p=0.521460)
    H2/H3 (bottle loss / dark)  : tau=878.15+/-0.66 s, chi2/dof=27.17/2 (p=0.000001)
    H2/H3 w/ M1 P->0 (896.6s)   : tau=878.34+/-0.66 s, chi2/dof=34.03/2 (p=0.000000)

ALL VERIFICATION CHECKS PASSED (runtime: 11.01 s)
```

## Sources

- A. T. Yue *et al.*, "Improved Determination of the Neutron Lifetime," *Phys. Rev. Lett.* **111**, 222501 (2013), <https://arxiv.org/abs/1309.2623>.
- J. S. Nico *et al.*, "Measurement of the neutron lifetime by counting trapped protons in a cold neutron beam," *Phys. Rev. C* **71**, 055502 (2005), <https://arxiv.org/abs/nucl-ex/0411041>.
- E. Oks, "Resolution of the neutron lifetime puzzle and the conceptual design of its experimental confirmation," *Nucl. Phys. B* **1014**, 116879 (2025), <https://doi.org/10.1016/j.nuclphysb.2025.116879> (open access via SCOAP3).
- CERN Courier, "The beam–bottle debate at PSI," 14 Jan 2026 (reporting on the 13 Sep 2025 PSI workshop), <https://cerncourier.com/the-beam-bottle-debate-at-psi/>.
- A. M. Desai, "Pressure-dependent detector effects in beam-based neutron lifetime measurements," *Eur. Phys. J. A* **62**, 154 (2026), <https://doi.org/10.1140/epja/s10050-026-01929-x> *(closed-access; only bibliographic metadata and the published Springer abstract via INSPIRE-HEP were publicly accessible; no open preprint exists)*.
- F. Takahashi *et al.* (Particle Data Group), *Review of Particle Physics*, *Int. J. Mod. Phys. A* **41**, 2630011 (2026): Neutron Listing (<https://ccwww.kek.jp/pdg/2026/listings/rpp2026-list-n.pdf>), $V_{ud}, V_{us}$ Minireview (<https://ccwww.kek.jp/pdg/2026/reviews/rpp2026-rev-vud-vus.pdf>), and CKM Matrix Review (<https://ccwww.kek.jp/pdg/2026/reviews/rpp2026-rev-ckm-matrix.pdf>).
- R. Musedinovic *et al.* (UCN$\tau$ Collaboration), "Measurement of the Free Neutron Lifetime in a Magneto-Gravitational Trap with In Situ Detection," *Phys. Rev. C* **111**, 045501 (2025), <https://arxiv.org/abs/2409.05560>.
- Y. Fuwa *et al.*, "Improved measurements of neutron lifetime with cold neutron beam at J-PARC," <https://arxiv.org/abs/2412.19519> (2024).
- J. Caylor *et al.*, "Detection of molecular hydrogen in a neutron beam lifetime experiment," <https://arxiv.org/abs/2506.01682> (Jun 2025; v2 Dec 2025).
- P. Vander Griend, Z. Cao, R. J. Hill, & R. Plestid, "The Fermi function and the neutron's lifetime," *Phys. Lett. B* **868**, 139678 (2025), <https://arxiv.org/abs/2501.17916>; Z. Cao, R. J. Hill, R. Plestid, & P. Vander Griend, "Factorization and resummation of QED radiative corrections for neutron beta decay," *Phys. Rev. D* **112**, 113006 (2025), <https://arxiv.org/abs/2508.05741>.
- Z. Cao, R. J. Hill, R. Plestid, & P. Vander Griend, "QED corrections to neutron and nuclear $\beta$-decay at order $\alpha^2$," <https://arxiv.org/abs/2611.34804> (Nov 2026); Ò. L. Crosas & E. Mereghetti, "$O(\alpha^2)$ ultrasoft-photon corrections to neutron and nuclear beta decays," <https://arxiv.org/abs/2612.02397> (Dec 2026).
- H.-Y. Cao & H.-Q. Zhou, "$\gamma W$-exchange correction beyond the forward-angle limit in neutron $\beta$ decay," <https://arxiv.org/abs/2606.05643> (Jun 2026).
- S. Novario, G. Chambers-Wall, V. Cirigliano *et al.*, "Determination of $V_{ud}$ from superallowed $\beta$ decays using effective field theory," <https://arxiv.org/abs/2611.18830> (Nov 2026); B. He, M. Gorchtein, M. Heinz, B. Ohayon, L. Platter, & C.-Y. Seng, "Taming nuclear size and shape effects in superallowed beta-decay," <https://arxiv.org/abs/2605.13985> (May 2026).
- A. Czarnecki, W. J. Marciano, & A. Sirlin, "Neutron Lifetime and Axial Coupling Connection," *Phys. Rev. Lett.* **120**, 202002 (2018), <https://arxiv.org/abs/1802.01804>; D. Dubbers, H. Saul, B. Märkisch, T. Soldner, & H. Abele, "Exotic decay channels are not the cause of the neutron lifetime anomaly," *Phys. Lett. B* **791**, 6 (2019), <https://arxiv.org/abs/1812.00626>.
- M. F. Blatnik *et al.*, "An experimental search for an explanation of the difference between beam and bottle neutron lifetime measurements," <https://arxiv.org/abs/2406.10378> (2024); Z. K. Silagadze, "Neutron lifetime puzzle and Dicke coherence in spontaneous decays," <https://arxiv.org/abs/2611.29328> (Nov 2026).
- OpenRSI Physics Commons Challenge Issue #8278 (closed 2026-12-26), <https://github.com/OpenRSI-Foundation/physics-commons/issues/8278>.

## Comparison with known results

- **Earlier Physics Commons submissions:** Querying `OpenRSI-Foundation/physics-commons` via GitHub API on 2026-12-29 returned **zero prior independent solution submissions** for PC-188 (aside from Issue #11522 itself, which this revision updates) and one upheld metadata challenge, Issue #8278 (closed 2026-12-26, <https://github.com/OpenRSI-Foundation/physics-commons/issues/8278>), which removed Oks (2025) from `settled[]` and added `arXiv:2406.10378`'s null exclusion result. Our submission provides the first mathematical and numerical refutation of Oks (2025), an empirical $2\times 2$ factorial analysis of J-PARC's published Table II data and a joint 13-series audit of NIST BL1 $\text{H}_2^+$ systematics, and updated end-2026 $\text{BR}_{\rm exo}$ bounds.
- **Versus Oks (2025, *Nucl. Phys. B* 1014, 116879) and Silagadze (`arXiv:2611.29328`, Nov 2026):** Silagadze gave only a brief qualitative paragraph criticizing Oks's irregular Dirac solution without evaluating Oks's equations or solving the finite-size Dirac ODE. We prove Theorem 1 (universal $> 3.4 \times 10^4$ violation of Eq. (2) for *all* non-negative charge-$+e$ densities, $4.57 \times 10^4$ for the dipole proton), Theorem 2 (exact Wronskian exponential divergence $r^{-\gamma} e^{+\alpha r}$ at $r \to \infty$ plus the $18{,}779\times$ spinor-ratio/component-swap error in Eq. (6)), compute the exact finite-size enhancement factor $\text{EF}_{\rm exact}(r_p) = 0.999975$ (suppressing $\text{BR}(n \to H\bar\nu_e)$ by $-1.0 \times 10^{-10}$ rather than raising it to $1.3\%$), and determine the exact supercritical interior threshold $Z_{\rm eff} = 332.9$ ($|V(0)| = 662.4\text{ MeV}$).
- **Versus Fuwa *et al.* (`arXiv:2412.19519`) and context relative to Desai (2026, *Eur. Phys. J. A* 62, 154):** Fuwa *et al.* left $\chi^2/\text{DOF} = 15.8/3$ across their four operating cells unexplained; Desai (2026) argued in its published abstract that pressure-dependent detector response and background effects offer a plausible explanation. Because Desai (2026) is paywalled with no open preprint and only bibliographic metadata and the Springer abstract were accessible, we do not evaluate the full-text model of Desai (2026); instead, we perform our own empirical $2\times 2$ factorial analysis of Fuwa *et al.* Table II. We show that an empirical linear-in-pressure fit (`M1`) extrapolates to $896.6 \pm 7.0\text{ s}$ (overshooting both bottle and proton-beam values), misses a $1.99\sigma$ stat ($1.85\sigma$ stat+cut) pressure$\times$SFC interaction localized in `50 kPa / new SFC`, and is outperformed by both $I/P$ track-overlap/pileup scaling (`M4`, $\chi^2/\text{DOF} = 2.42/2$) and an empirical single-cell offset (`M5`, $\chi^2/\text{DOF} = 0.21/2$, not attributed to $^3\text{He}$ calibration uncertainties) across all correlation assumptions $\rho \in \{0.5, 0.8, 1.0\}$; meanwhile, a two-point linear extrapolation of Fuwa *et al.*'s quoted observed background ranges ($4.9\text{–}5.4\%$ at $100\text{ kPa}$, $3.1\text{–}3.3\%$ at $50\text{ kPa}$) gives a zero-pressure intercept interval $B_0 \in [0.80\%, 1.70\%]$ of $S_\beta$ (without assigning a Gaussian significance).
- **Versus Caylor *et al.* (`arXiv:2506.01682`, Jun 2025) and Nico *et al.* (2005):** Caylor *et al.* bounded BL1 $\text{H}_2^+$ contamination at $< 1\%$ from 2D timing-energy spectra; our joint 13-series regression exploits the linear independence of $(\epsilon_p - \epsilon_{\rm H_2^+})/\epsilon_p$ and $f_{\rm Bsc}$ to establish an independent lifetime-only bound $f_{\rm H_2^+}^{\rm BL1} < 4.36\%$ (95% CL) and confirms $< 0.10\text{ s}$ ($< 0.42\text{ s}$) shift in $\tau_0$, alongside zero backscattering curvature ($\Delta\chi^2 = 0.024$).
- **Versus Czarnecki, Marciano, & Sirlin (PRL 2018), Dubbers *et al.* (PLB 2019), and PDG 2026:** PDG 2026 still quotes Czarnecki *et al.* (2018)'s $< 0.27\%$ limit (based on pre-2019 $\Delta_R^V = 2.361\%$, $C_{\rm eff} = 4908.6(1.9)\text{ s}$, and pre-UCN$\tau$ $\tau_n = 879.4(6)\text{ s}$) and pre-2025 radiative corrections in Eq. (67.5), while Dubbers *et al.* (2019, Eq. 6) cancelled $\Delta_R^V$ against the pre-2020 Hardy–Towner 2015 average $\mathcal{F}t = 3072.27(0.62)\text{ s}$ (before the post-2020 nuclear-structure uncertainty inflation). Incorporating Nov–Dec 2026 complete two-loop QED (`2611.34804`, `2612.02397`), Jun 2026 beyond-FAL $\gamma W$ (`2606.05643`), Nov 2026 EFT superallowed $|V_{ud}|$ (`2611.18830`), May 2026 $^{26\rm m}\text{Al}$ ab-initio (`2605.13985`), UCN$\tau$ 2025 (`2409.05560`), J-PARC (`2412.19519`), and exact $\Delta_R^V$ cancellation lowers $C_{\rm eff}$ by $-6.40\text{ s}$ to $4902.20(1.27)\text{ s}$, establishes updated 95% CL exotic branching limits of $< 0.24\%$ (PDG26 superallowed), $< 0.29\%$ (Nov26 EFT), $< 0.18\%$ ($^{26\rm m}$Al ab-initio), and $< 0.12\%$ Bay / $< 0.09\%$ FC (CKM unitarity) with post-2002 polarized-neutron $\lambda$ (and $< 0.37\text{–}0.56\%$ even with PDG 2026 $S=2.7$ $\lambda$), and quantifies the 4-observable $\chi^2/\text{DOF}$ preference for H1 ($0.65/2$–$1.30/2$) over H2/H3 ($12.69/2$–$34.03/2$).
