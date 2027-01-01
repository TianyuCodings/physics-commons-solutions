## Result

With all other dimensionless Standard Model parameters ($m_u/\Lambda_{\mathrm{QCD}}^{(3)}$, $m_d/\Lambda_{\mathrm{QCD}}^{(3)}$, $m_{c,b,t}/\Lambda_{\mathrm{QCD}}^{(3)}$, $\alpha$, $m_e/\Lambda_{\mathrm{QCD}}^{(3)}$, $G_F \Lambda_{\mathrm{QCD}}^{(3)\,2}$, $G_N \Lambda_{\mathrm{QCD}}^{(3)\,2}$) held fixed in three-flavor QCD (equivalently at fixed $\Lambda_{\mathrm{QCD}}^{(4)}$ with $m_c/\Lambda_{\mathrm{QCD}}^{(4)}$ fixed), we compute the linear response of light-nucleus binding energies, $NN$ scattering parameters, all 13 primary Big Bang nucleosynthesis (BBN) thermal reaction rates (plus inverse deuteron photodisintegration), and primordial light-element abundances to a small variation of $m_s/\Lambda_{\mathrm{QCD}}^{(3)}$ near its physical value, including **both** the nucleon-mass shift and **changes in nuclear interactions** together with a complete correlated uncertainty budget.

1. **Scheme/cutoff dependence of the kinetic-only approximation (`arXiv:2502.15409`):** Holding the nuclear potential $V$ fixed while varying $m_N$ satisfies the exact quantum-mechanical Hellmann–Feynman identity $K_{B_A}^{m_N}|_{V\,\text{fixed}} = +\langle T \rangle_A / B_A$. Because $\langle T \rangle_d / B_d$ is explicitly regulator-dependent—ranging from $4.597$ (square well) and $5.276$ (NLEFT, $a=1.32\,\mathrm{fm}$) to $5.290\text{--}6.149$ across the five N$^2$LO chiral EFT cutoffs ($\Lambda = 450\text{--}600\,\mathrm{MeV}$), $8.63\text{--}8.90$ in Argonne AV14/AV18, and diverging linearly in sharp-cutoff LO pionless EFT as
   $$\left.\frac{\partial \ln B_d}{\partial \ln m_N}\right|_{C_0\,\text{fixed}} = \frac{2(x - \arctan x)}{\arctan x - \frac{x}{1+x^2}} - 1 = \frac{4}{\pi}\frac{\Lambda}{\gamma} + \left(\frac{16}{\pi^2} - 3\right) + \mathcal{O}\!\left(\frac{\gamma}{\Lambda}\right) \xrightarrow{\Lambda \to \infty} +\infty \quad (x \equiv \Lambda/\gamma)$$
   (evaluating to $+4.37, +11.24, +15.40, +26.52$ at $\Lambda = 200, 450, 600, 1000\,\mathrm{MeV}$, while differentiating the truncated gap equation $C_0^{-1} = \frac{m_N}{4\pi}(\gamma - \frac{2}{\pi}\Lambda)$ gives $-3 + \frac{4}{\pi}\frac{\Lambda}{\gamma} = +2.57, +9.54, +13.72, +24.86$)—bare short-range contact couplings must vary with $m_s$ to restore renormalization-group (RG) invariance. The kinetic-only deuteron response $K_{B_d}^{s,\text{kin}} = +0.252 \pm 0.036$ of Meißner, Metsch, and Meyer (`arXiv:2502.15409`) is therefore scheme- and cutoff-dependent and omits the dominant interaction uncertainty.

2. **Deuteron and two-nucleon responses (kinetic + interaction):** Using a momentum-space N$^2$LO chiral EFT Lippmann–Schwinger solver with Bonn-B resonance saturation across all five cutoff combinations of Berengut et al. (`arXiv:1301.1738`), updated with FLAG 2024 ($\sigma_s = 44.9(6.4)\,\mathrm{MeV} \implies K_N^s = 0.0478(68)$), exact $\mu$-invariant 1-loop SU(3) ChPT using HPQCD 13A (`arXiv:1303.1670`) correlated $(L_4^r, L_6^r)$ ($\rho_{L_4,L_6} = +0.907 \implies K_\pi^s = +0.043(40)$, $K_{F_\pi}^s = +0.010(76)$, $\rho_{\pi,F_\pi} = +0.134$), SU(3) inverse-amplitude-method (IAM) meson slopes ($K_\sigma^s = 0.01(5)$, $K_\rho^s = 0.02(4)$, $K_\omega^s = K_\rho^s + 0.003(10)$), $\eta(548)$ exchange, and $\Delta(1232)$-saturated subleading two-pion exchange ($K_\Delta^s = 0.057(20)$ from `arXiv:1307.1896`), we find for Fit 3 ($\Lambda = 550\,\mathrm{MeV}, \tilde{\Lambda} = 600\,\mathrm{MeV}$):
   - **Pure $1/M_M^2$ resonance saturation (fixed form-factor cutoffs, `vary_ff=False`):**
     $$K_{B_d}^s = +0.74 \pm 2.01, \qquad K_{a_{1S0}}^s = +1.88 \pm 5.64, \qquad K_{a_{3S1}}^s = -0.33 \pm 0.83, \qquad \rho(K_{B_d}^s, K_{a_{1S0}}^s) = +0.81.$$
   - **On-shell Bonn-B form-factor variation (`vary_ff=True`, literal `arXiv:1301.1738` prescription):**
     $$K_{B_d}^s = +1.20 \pm 2.97, \qquad K_{a_{1S0}}^s = +3.20 \pm 8.03, \qquad K_{a_{3S1}}^s = -0.52 \pm 1.23, \qquad \rho(K_{B_d}^s, K_{a_{1S0}}^s) = +0.91.$$
   - **Tighter raw SU(3)-IAM errors (`arXiv:1001.5237`, `vary_ff=False` / `True`):** $K_{B_d}^s = +1.00 \pm 1.01$ / $+1.28 \pm 1.31$.
   - **Independent multi-nucleon cross-check via Argonne potentials (`arXiv:0709.0077` updated with identical modern FLAG 2024 / IAM / $\Delta$ inputs):**
     $$K_{B_d}^s = +0.58 \pm 0.86\;\text{(AV28)}, \qquad +0.61 \pm 0.94\;\text{(AV14)}, \qquad +0.81 \pm 1.71\;\text{(AV18+UIX)},$$
     with full correlated $A = 3\text{--}8$ responses (AV18+UIX): $K_{B(^3\mathrm{H})}^s = +0.76 \pm 1.96$, $K_{B(^3\mathrm{He})}^s = +0.82 \pm 2.09$, $K_{B(^4\mathrm{He})}^s = +0.56 \pm 1.48$, $K_{B(^5\mathrm{He})}^s = +0.62 \pm 1.67$, $K_{B(^6\mathrm{Li})}^s = +0.68 \pm 1.77$, $K_{B(^7\mathrm{Li})}^s = +0.73 \pm 1.96$, $K_{B(^7\mathrm{Be})}^s = +0.77 \pm 2.06$, $K_{B(^8\mathrm{Be})}^s = +0.67 \pm 1.81$.
   - **QCD Feynman–Hellmann nuclear strange sigma term:** $\sigma_{B; s,d} \equiv \sigma_s(d) - 2\sigma_s(N) = -B_d K_{B_d}^s = -1.64 \pm 4.47\,\mathrm{MeV}$ (`vary_ff=False`) to $-2.67 \pm 6.61\,\mathrm{MeV}$ (`vary_ff=True`), consistent in scale with NPLQCD's direct lattice result $\sigma_{B;s,d} = -1.5 \pm 2.4\,\mathrm{MeV}$ at $m_\pi \sim 806\,\mathrm{MeV}$ (`arXiv:1712.03221`), while strongly disfavoring the SU(3)-singlet Walecka estimates $K_{B_d}^s \approx -17$ to $-13$ (`hep-ph/0212403`, `arXiv:2211.03325`).

3. **All 13 BBN thermal reaction rates and primordial abundance sensitivities:** Evaluating Rupak's N$^4$LO $E1_V$ + N$^2$LO $M1_V$ $p(n,\gamma)d$ cross section (`nucl-th/9911018`), the EXFOR $S$-factor parameterizations (`arXiv:2502.15409` Appendix B) including the four omitted $A=7$ reactions, weak $n\leftrightarrow p$ / $\tau_n$ ($K_{g_A}^s, K_{Q_N}^s = 0.00 \pm 0.03$), and the Breit–Wigner resonance shifts $\delta E_r$ of $^5\mathrm{He}^*$ ($49.7\,\mathrm{keV}$) in $t(d,n)^4\mathrm{He}$ and $^5\mathrm{Li}^*$ ($217.5\,\mathrm{keV}$) in $^3\mathrm{He}(d,p)^4\mathrm{He}$ following the **recommended midpoint average** of Berengut, Flambaum, and Dmitriev (`arXiv:0907.2288`, Sec. III—averaging the minimum equal-fractional-shift bound and the maximum equal-absolute-shift bound, with their half-difference propagated as a correlated prescription uncertainty) at $T_9 = 0.8$:
   - Deuteron photodisintegration $d(\gamma,n)p$: $-21.4 \pm 58.4$ (N$^2$LO ChEFT `F`) / $-23.2 \pm 47.3$ (AV18+UIX), vs $-7.38 \pm 1.05$ (`2502.15409`).
   - Omitted $A=7$ capture rates (AV18+UIX): $t(\alpha,\gamma)^7\mathrm{Li}$ gives $+7.05 \pm 20.5$; $^3\mathrm{He}(\alpha,\gamma)^7\mathrm{Be}$ gives $+10.29 \pm 30.0$.
   - Resonant $A=5$ rates (AV18+UIX, BFD recommended average, combining hadronic and prescription uncertainties in quadrature): including $\delta E_r$ shifts $t(d,n)^4\mathrm{He}$ from $+0.12 \pm 0.61$ to **$-52.6 \pm 165.4\,(\text{had}) \pm 76.6\,(\text{pres}) = -52.6 \pm 182.3$** (spanning $+24.1 \pm 39.5$ in the minimum equal-fractional case to $-129.2 \pm 370.2$ in the equal-absolute-shift case), and shifts $^3\mathrm{He}(d,p)^4\mathrm{He}$ to **$+2.01 \pm 6.78\,(\text{had}) \pm 3.10\,(\text{pres}) = +2.01 \pm 7.46$** at $T_9 = 0.8$ (and **$+19.9 \pm 64.5\,(\text{had}) \pm 32.6\,(\text{pres}) = +19.9 \pm 72.3$** at $T_9 = 0.3$, spanning $-1.09 \pm 1.50$ to $+5.10 \pm 15.1$ at $T_9=0.8$ and $-12.8 \pm 22.8$ to $+52.5 \pm 151.7$ at $T_9=0.3$).
   - Propagating the full correlated nuclear, weak, and $A=5$ resonance covariances through a self-contained 12-reaction + weak BBN ODE network yields:

   | Model | $\partial\ln(\mathrm{D/H})/\partial\ln m_s$ | $\partial\ln(^3\mathrm{He/H})/\partial\ln m_s$ | $\partial\ln Y_P/\partial\ln m_s$ | $\partial\ln(^7\mathrm{Li/H})/\partial\ln m_s$ |
   |---|---:|---:|---:|---:|
   | `2502.15409` NLEFT (0,0) kin. only | $-1.10 \pm 0.16$ | $-0.17 \pm 0.02$ | $+0.174 \pm 0.025$ | $-3.21 \pm 0.46$ ($A=7$ fixed) |
   | N$^2$LO ChEFT (`F`) + PEFT | $-5.43 \pm 14.99$ | $+0.20 \pm 0.84$ | $+0.526 \pm 1.436$ | $-35.2 \pm 93.6$ ($A=7$ fixed) |
   | N$^2$LO ChEFT (`T`) + PEFT | $-8.99 \pm 22.36$ | $+0.31 \pm 0.92$ | $+0.859 \pm 2.128$ | $-57.3 \pm 139.4$ ($A=7$ fixed) |
   | N$^2$LO ChEFT (`F`) + AV18-ratios | $-4.07 \pm 11.40$ | $-0.46 \pm 1.54$ | $+0.518 \pm 1.416$ | $+21.3 \pm 58.7$ |
   | N$^2$LO ChEFT (`F`) + PEFT (raw IAM) | $-7.51 \pm 6.51$ | $+0.30 \pm 0.69$ | $+0.714 \pm 0.706$ | $-47.9 \pm 42.2$ ($A=7$ fixed) |
   | AV18+UIX (full $A=2\text{--}7$, no $\delta E_r$) | $-4.58 \pm 11.17$ | $-0.44 \pm 0.53$ | $+0.572 \pm 1.228$ | $+24.3 \pm 64.4$ |
   | **AV18+UIX ($+\delta E_r$, BFD avg)** | **$-5.68 \pm 14.82$** | **$-10.03 \pm 35.18$** | **$+0.573 \pm 1.231$** | **$+17.65 \pm 44.51$** |
   | *AV18+UIX ($+\delta E_r$, BFD min / max)* | *$-3.87(9.89)$ / $-7.48(19.53)$* | *$+5.76(10.77)$ / $-25.82(73.64)$* | *$+0.571(1.227)$ / $+0.574(1.234)$* | *$+28.4(72.0)$ / $+6.88(14.41)$* |
   | AV14 (full $A=2\text{--}7$, no $\delta E_r$) | $-3.36 \pm 6.58$ | $-0.33 \pm 0.15$ | $+0.427 \pm 0.687$ | $+21.3 \pm 48.5$ |
   | **AV14 ($+\delta E_r$, BFD avg)** | **$-4.30 \pm 9.47$** | **$-8.56 \pm 27.37$** | **$+0.428 \pm 0.689$** | **$+15.63 \pm 32.89$** |

   (For `AV18+UIX (+dEr, BFD avg)`, the uncertainty breakdown $(\sigma_{\mathrm{had}}, \sigma_{\mathrm{pres}})$ is $(14.71, 1.80)$ for $\mathrm{D/H}$, $(31.44, 15.79)$ for $^3\mathrm{He/H}$, $(1.231, 0.001)$ for $Y_P$, and $(43.19, 10.77)$ for $^7\mathrm{Li/H}$.)

4. **Cosmological implication & precision target:** Across every interaction-inclusive nuclear model—even under the tightest raw SU(3)-IAM errors—the interaction uncertainty on $K_{B_d}^s$ is $24\text{--}82\times$ larger than `arXiv:2502.15409`'s $\pm 0.036$, and $\partial\ln(\mathrm{D/H})/\partial\ln m_s$, $\partial\ln(^3\mathrm{He/H})/\partial\ln m_s$, and $\partial\ln Y_P/\partial\ln m_s$ all remain consistent with zero within $1\sigma$ ($|\text{val}|/\sigma \approx 0.28\text{--}1.15$). Consequently, the tight bound $|\Delta m_s/m_s| \le 5.1\%$ of `arXiv:2502.15409` relies critically on fixing the nuclear interaction; once interaction uncertainties are included, no model-independent finite linear BBN upper bound on $|\delta m_s/m_s|$ holds at $1\sigma$–$2\sigma$. Establishing a $3\sigma$ non-zero $K_{B_d}^s$ requires direct physical-point lattice-QCD determinations of the deuteron strange sigma term to $|\Delta \sigma_{B; s,d}| \le 0.19\text{--}0.89\,\mathrm{MeV}$ (or short-range meson sensitivities to $|\Delta K_{\sigma,\omega}^s| \le 0.002\text{--}0.013$).

## Claim

improvement of the published record

## Which open part

The published partial progress in Meißner, Metsch, and Meyer (`arXiv:2502.15409`, JHEP 06 (2025) 244, Secs. 3.1–4) explicitly left open:
1. **Nuclear-interaction contributions and the full uncertainty budget for $K_{B_d}^s$ and $A=3\text{--}7$ binding energies:** `arXiv:2502.15409` held the nuclear interaction fixed (varying only $m_N$ in the kinetic energy), assumed a fixed strange quark condensate, and omitted interaction uncertainties. Meanwhile, Berengut et al. (`arXiv:1301.1738`, Sec. 2.2) computed $K_R^s$ for light mesons but explicitly stopped before propagating $m_s$ into the $NN$ potential or BBN, while Walecka-model estimates (`hep-ph/0212403`, `arXiv:2211.03325`) gave $K_{B_d}^s \approx -17$ to $-13$, disagreeing in sign and by a factor of $\sim 50$ with `arXiv:2502.15409`.
2. **Complete BBN thermal reaction-rate responses beyond the 8 kinetic-only reactions of `arXiv:2502.15409`:** `arXiv:2502.15409` varied only 8 reactions involving $A \le 4$ nuclei, omitting the four $A=7$ reactions ($t(\alpha,\gamma)^7\mathrm{Li}$, $^3\mathrm{He}(\alpha,\gamma)^7\mathrm{Be}$, $^7\mathrm{Be}(n,p)^7\mathrm{Li}$, $^7\mathrm{Li}(p,\alpha)^4\mathrm{He}$), the weak $n \leftrightarrow p$ / $\tau_n$ sector ($g_A(m_s)$, $Q_N(m_s)$), and the Breit–Wigner resonance-energy shifts $\delta E_r$ of $^5\mathrm{He}^*$ and $^5\mathrm{Li}^*$ in $t(d,n)^4\mathrm{He}$ and $^3\mathrm{He}(d,p)^4\mathrm{He}$ (including the prescription uncertainty of `arXiv:0907.2288` Sec. III).
3. **Scale-setting, scheme-dependence, and 3-body scaling diagnosis:** Clarifying $\Lambda_{\mathrm{QCD}}^{(3)}$ vs $\Lambda_{\mathrm{QCD}}^{(2)}$ scale-fixing, performing direct 3-body pionless-EFT STM and fixed-potential Faddeev calculations to diagnose the factor-of-$2.5$ discrepancy inside `arXiv:2502.15409` between Eq. (3.7) ($K_{B_{^3\mathrm{He}}}^{m_N} = 9.05$) and direct NLEFT Eq. (3.9) ($3.662$), and quantifying what precision in lattice QCD is required to restore a robust BBN bound on $\delta m_s/m_s$.

All three open parts are directly addressed quantitatively below. What remains open for future ab-initio lattice QCD is a direct physical-pion-mass determination of the two-body strange scalar matrix elements $\sigma_{B; s,d}$ and $\sigma_{B; s,^3\mathrm{He}}$ at the $\le 0.2\text{--}0.9\,\mathrm{MeV}$ precision level.

## Derivation

### 1. Exact QCD Feynman–Hellmann Relation, Scale-Setting, and Cutoff Dependence

In three-flavor QCD with active $u, d, s$ quarks and fixed bare dimensionless ratios ($m_u/\Lambda_{\mathrm{QCD}}^{(3)}$, $m_d/\Lambda_{\mathrm{QCD}}^{(3)}$, $\alpha$), the exact QCD Feynman–Hellmann theorem relates the linear strange-quark mass response of any nuclear binding energy $B_A = Z m_p + (A-Z) m_n - M_A$ directly to the nuclear strange sigma term $\sigma_s(A) \equiv m_s \langle A | \bar{s} s | A \rangle / (2 M_A)$:
$$K_{B_A}^s \equiv \left.\frac{\partial \ln (B_A / \Lambda_{\mathrm{QCD}}^{(3)})}{\partial \ln (m_s / \Lambda_{\mathrm{QCD}}^{(3)})}\right|_{m_{u,d}/\Lambda_{\mathrm{QCD}}^{(3)}} = \frac{A\,\sigma_s(N) - \sigma_s(A)}{B_A} = -\frac{\sigma_{B; s,A}}{B_A}, \qquad \sigma_{B; s,A} \equiv \sigma_s(A) - A\,\sigma_s(N).$$
Two exact clarifications follow immediately:
1. **No constant-condensate assumption is needed at linear order:** By the Feynman–Hellmann theorem, $\partial m_N / \partial \ln m_s = m_s \langle N | \bar{s} s | N \rangle \equiv \sigma_s(N)$ holds identically without assuming $\langle N|\bar{s}s|N\rangle$ is constant (note also a dimensional typo in `arXiv:2502.15409` Eq. (2.4), which omits $m_N$ from $|\Delta m_s/m_s| = (m_N/\sigma_s)|\Delta m_N/m_N|$, though their numerical Sec. 4 evaluation $2.3\,\mathrm{MeV}/44.9\,\mathrm{MeV} = 5.1\%$ uses the dimensionally correct formula).
2. **Scale-setting ($\Lambda_{\mathrm{QCD}}^{(3)}$ vs $\Lambda_{\mathrm{QCD}}^{(4)}$ vs $\Lambda_{\mathrm{QCD}}^{(2)}$):** Because $m_c \gg \Lambda_{\mathrm{QCD}}^{(3)} = 338(10)\,\mathrm{MeV}$ (FLAG 2024, `arXiv:2411.04268`, *Strong coupling $\alpha_s$* section), integrating out heavy flavors $c,b,t$ with fixed $m_{c,b,t}/\Lambda_{\mathrm{QCD}}^{(4,5,6)}$ keeps $\Lambda_{\mathrm{QCD}}^{(3)}$ completely independent of $m_s$; hence holding $\Lambda_{\mathrm{QCD}}^{(3)}$ fixed is identical to holding $\Lambda_{\mathrm{QCD}}^{(4)}$ fixed. Conversely, $m_s(2\,\mathrm{GeV}) \approx 93\,\mathrm{MeV} \ll \Lambda_{\overline{\mathrm{MS}}}^{(3)} = 338(10)\,\mathrm{MeV}$, so the strange quark cannot be perturbatively decoupled into $\Lambda_{\mathrm{QCD}}^{(2)}$. If one formally matched at 1-loop ($\beta_0^{(3)} = 9$, $\beta_0^{(2)} = 29/3$), $\Lambda^{(2)} = m_s^{2/29}(\Lambda^{(3)})^{27/29}$, holding $\Lambda_{\mathrm{QCD}}^{(2)}$ fixed instead of $\Lambda_{\mathrm{QCD}}^{(3)}$ would spuriously shift every dimensionless binding response to $\frac{29}{27} K_{B_A}^s + \frac{2}{27}(K_{B_A}^q - 1)$.

**Exact RG/cutoff dependence of fixed-potential kinetic variations:** For a non-relativistic nuclear Hamiltonian $H = \hat{T}(m_N) + V$, with $\hat{T} = \sum_i \mathbf{p}_i^2 / (2 m_N) - \mathbf{P}_{\mathrm{cm}}^2/(2 A m_N)$, differentiating $E_A = -B_A = \langle \psi_A | H | \psi_A \rangle$ with respect to $m_N$ at fixed $V$ yields the exact Hellmann–Feynman theorem
$$\left.K_{B_A}^{m_N}\right|_{V\,\text{fixed}} = -\frac{m_N}{B_A}\left\langle \psi_A \left| \frac{\partial \hat{T}}{\partial m_N} \right| \psi_A \right\rangle = +\frac{\langle T \rangle_A}{B_A}.$$
In any effective field theory, $\langle T \rangle_A(\Lambda)$ is not an observable and depends explicitly on the momentum regulator $\Lambda$. Analytically, in leading-order pionless EFT with a sharp cutoff $\Lambda$, the deuteron bound-state gap equation for $\gamma = \sqrt{m_N B_d} = 45.702\,\mathrm{MeV}$ is
$$C_0^{-1}(\Lambda) = -\frac{m_N}{2\pi^2}\int_0^\Lambda \frac{p^2\,dp}{p^2+\gamma^2} = -\frac{m_N}{2\pi^2}\left[\Lambda - \gamma\arctan\!\left(\frac{\Lambda}{\gamma}\right)\right] = \frac{m_N}{4\pi}\left(\gamma - \frac{2}{\pi}\Lambda - \frac{2\gamma^2}{\pi\Lambda} + \mathcal{O}\!\left(\frac{\gamma^4}{\Lambda^3}\right)\right).$$
Differentiating the **exact** sharp-cutoff gap equation at fixed bare $C_0$ and fixed $\Lambda$ (using $B_d = \gamma^2/m_N \implies d\ln B_d = 2\,d\ln\gamma - d\ln m_N$, with $x \equiv \Lambda/\gamma$) yields
$$\left.\frac{\partial \ln \gamma}{\partial \ln m_N}\right|_{C_0\,\text{fixed}} = \frac{x - \arctan x}{\arctan x - \frac{x}{1+x^2}} \implies \left.\frac{\partial \ln B_d}{\partial \ln m_N}\right|_{C_0\,\text{fixed}} = \frac{2(x - \arctan x)}{\arctan x - \frac{x}{1+x^2}} - 1 \equiv \frac{\langle T\rangle_d}{B_d},$$
which equals $\langle T\rangle_d/B_d$ identically for the sharp-cutoff bound-state wave function $\psi(p) \propto \theta(\Lambda - p)/(p^2 + \gamma^2)$. Expanding for large $x = \Lambda/\gamma \gg 1$ gives
$$\left.\frac{\partial \ln B_d}{\partial \ln m_N}\right|_{C_0,\,\text{exact}} = \frac{4}{\pi}\frac{\Lambda}{\gamma} + \left(\frac{16}{\pi^2} - 3\right) + \mathcal{O}\!\left(\frac{\gamma}{\Lambda}\right) \approx \frac{4}{\pi}\frac{\Lambda}{\gamma} - 1.379 + \mathcal{O}\!\left(\frac{\gamma}{\Lambda}\right) \xrightarrow{\Lambda \to \infty} +\infty,$$
evaluating to **$+4.37, +11.24, +15.40, +26.52$** at $\Lambda = 200, 450, 600, 1000\,\mathrm{MeV}$ (verified in `verify.py` against both numerical root-finding of the gap equation and direct quadrature of $\langle T\rangle_d/B_d$ to $<10^{-8}$). By contrast, differentiating the **truncated** relation $C_0^{-1} = \frac{m_N}{4\pi}(\gamma - \frac{2}{\pi}\Lambda)$ (dropping the $\mathcal{O}(\gamma^2/\Lambda)$ term before differentiating) gives $\partial\ln\gamma/\partial\ln m_N = -1 + \frac{2\Lambda}{\pi\gamma}$ and therefore
$$\left.\frac{\partial \ln B_d}{\partial \ln m_N}\right|_{C_0,\,\text{trunc}} = 2\!\left(-1 + \frac{2\Lambda}{\pi\gamma}\right) - 1 = -3 + \frac{4}{\pi}\frac{\Lambda}{\gamma},$$
evaluating to **$+2.57, +9.54, +13.72, +24.86$** at $\Lambda = 200, 450, 600, 1000\,\mathrm{MeV}$; the constant shift $+\frac{16}{\pi^2} \approx +1.621$ between the exact asymptotic expansion and the truncated derivative arises because the dropped $\mathcal{O}(\gamma^2/\Lambda)$ term in $C_0^{-1}$ produces an $\mathcal{O}(\gamma/\Lambda)$ correction to $\partial_\gamma C_0^{-1}$ that multiplies the leading $\mathcal{O}(\Lambda/\gamma)$ term. Across realistic potentials, $\langle T \rangle_d / B_d$ likewise varies by nearly a factor of two: $4.597$ (square well, `2502.15409`), $5.276$ (NLEFT $a=1.32\,\mathrm{fm}$, `2502.15409`), $5.290\text{--}6.149$ (our N$^2$LO chiral EFT fits $\Lambda = 450\text{--}600\,\mathrm{MeV}$), $8.63$ (AV14), and $8.90$ (AV18, `0709.0077`). The bare contact interactions must therefore carry an $m_s$-dependence canceling the cutoff dependence of $\langle T \rangle_A(\Lambda)$.

### 2. Hadronic $m_s$-Input Budget and Correlated 1-Loop SU(3) ChPT

We compile every hadronic $K_H^s \equiv \partial \ln(H/\Lambda_{\mathrm{QCD}}^{(3)})/\partial \ln(m_s/\Lambda_{\mathrm{QCD}}^{(3)})$ from opened lattice-QCD, ChPT, and dispersive sources:

1. **Nucleon mass ($K_N^s$):** From FLAG 2024 (`arXiv:2411.04268`, *Nucleon matrix elements* section), $\sigma_s = 44.9(6.4)\,\mathrm{MeV}$ ($N_f = 2+1$) gives $K_N^s = 0.0478 \pm 0.0068$ (for $N_f = 2+1+1$, $\sigma_s = 41.0(8.8)\,\mathrm{MeV} \implies K_N^s = 0.0437 \pm 0.0094$).
2. **Pion mass ($K_\pi^s$) and decay constant ($K_{F_\pi}^s$) in 1-loop SU(3) ChPT:** Differentiating the 1-loop Gasser–Leutwyler expressions (Nebreda & Peláez, `arXiv:1001.5237` Sec. II) with $B_0 m_s = M_K^2 - \frac{1}{2} M_\pi^2 = 0.23613\,\mathrm{GeV}^2$ and $\partial M_\eta^2/\partial \ln m_s = \frac{4}{3} B_0 m_s$ gives
   $$K_\pi^s = \frac{B_0 m_s}{F^2}\left[8\big(2 L_6^r(\mu) - L_4^r(\mu)\big) - \frac{1}{144\pi^2}\left(\ln\frac{M_\eta^2}{\mu^2} + 1\right)\right], \qquad K_{F_\pi}^s = \frac{B_0 m_s}{F^2}\left[8 L_4^r(\mu) - \frac{1}{32\pi^2}\left(\ln\frac{M_K^2}{\mu^2} + 1\right)\right].$$
   Using $\Gamma_4 = 1/8$, $\Gamma_6 = 11/144$ ($2\Gamma_6 - \Gamma_4 = 1/36$), the renormalization-scale dependence cancels identically ($\mu\, dK_\pi^s/d\mu = \mu\, dK_{F_\pi}^s/d\mu = 0$, verified to $<10^{-14}$ in `verify.py`). From HPQCD 13A (`arXiv:1303.1670` Sec. III, entering FLAG 2024 Summary Table 5): $L_4^r(M_\eta) = 0.36(34)\times 10^{-3}$, $L_6^r(M_\eta) = 0.32(20)\times 10^{-3}$, and $2L_6^r(M_\eta) - L_4^r(M_\eta) = 0.28(17)\times 10^{-3}$. Running to $\mu = 770\,\mathrm{MeV}$ reproduces FLAG 2024 Table 5 ($L_4^r = +0.091\times 10^{-3}$ vs $+0.09$; $L_6^r = +0.155\times 10^{-3}$ vs $+0.16$). Crucially, the quoted uncertainty on $2L_6^r - L_4^r$ determines the exact correlation coefficient:
   $$\rho(L_4^r, L_6^r) = \frac{4\sigma_6^2 + \sigma_4^2 - \sigma_{2L_6-L_4}^2}{4\sigma_4\sigma_6} = +0.9070 \implies \rho(K_\pi^s, K_{F_\pi}^s) = +0.1341.$$
   Ignoring this strong positive $(L_4^r, L_6^r)$ correlation would inflate $\sigma(K_\pi^s)$ by $3\times$ and introduce a spurious negative correlation $-0.65$. Including the NNLO ChPT truncation uncertainty from replacing $F = F_\pi = 92.2\,\mathrm{MeV}$ by $F_0 = 80.3\,\mathrm{MeV}$ (FLAG 2024) in quadrature yields $K_\pi^s = +0.0427 \pm 0.0401$ and $K_{F_\pi}^s = +0.0097 \pm 0.0762$ (for comparison we also evaluate `arXiv:1301.1738` Table I: $K_\pi^s = 0.00(5)$, $K_{F_\pi}^s = 0.00(6)$).
3. **Axial coupling ($K_{g_A}^s$) and $n\text{--}p$ mass splitting ($K_{Q_N}^s$):** Hermsen, Isken, Thoma, and Lutz (`arXiv:2402.04905`, Table 4) obtain $G_A(0) = 1.2284^{+0.0021}_{-0.0059}$ on $N_f = 2$ lattice ensembles vs empirical $1.2754$, indicating a $+3.6\%$ integrated strange-sea shift from $m_s = \infty$ to physical $m_s$; FLAG 2024 gives $g_A^{u-d} = 1.265(20)$ ($N_f=2+1$). We adopt $K_{g_A}^s = 0.00 \pm 0.03$. For $Q_N = m_n - m_p = 1.2933\,\mathrm{MeV}$, $\bar{s}s$ is an isoscalar operator so $\partial Q_N/\partial m_s$ vanishes in the isospin limit and enters only at $\mathcal{O}((m_d - m_u)m_s, \alpha m_s)$; we assign $K_{Q_N}^s = 0.00 \pm 0.03$.
4. **Heavy non-strange mesons ($K_\sigma^s, K_\rho^s, K_\omega^s$), $\Delta(1232)$ ($K_\Delta^s$), and hidden-strangeness mesons ($\eta, a_0, f_0$):** From SU(3) unitarized ChPT (IAM, `arXiv:1001.5237` Sec. IV and `arXiv:1301.1738` Table I), the $\sigma/f_0(500)$ is dynamically generated from $\pi\pi$ scattering with tiny strange-quark sensitivity: conservative averages are $K_\sigma^s = +0.01 \pm 0.05$ and $K_\rho^s = +0.02 \pm 0.04$ (raw IAM fits in `1001.5237` / `1301.1738` give $K_\sigma^s = -0.014 \pm 0.008$, $K_\rho^s = +0.002 \pm 0.015$). For $\omega(782)$, ideal $\omega\text{--}\phi$ mixing deviates by $\delta_V \approx 3.6^\circ$ ($\sin^2\delta_V \approx 0.004$), shifting $K_\omega^s \approx K_\rho^s + 0.003 \pm 0.010$ (we test both $\omega\text{--}\rho$ correlated and independent cases). For $\Delta(1232)$, Ren, Geng, and Meng (`arXiv:1307.1896`, Table VI) span $\sigma_{s\Delta} = 41(41)$ to $93(12)\,\mathrm{MeV}$, giving $\sigma_{s\Delta} = 70 \pm 25\,\mathrm{MeV}$ ($K_\Delta^s = 0.0568 \pm 0.0203$) and shifting $\Delta$-saturated subleading $\pi N$ LECs $c_{3,4} \propto (m_\Delta - m_N)^{-1}$ by $K_{c_{3,4}}^s = -(\sigma_{s\Delta} - \sigma_{sN})/(m_\Delta - m_N) = -0.086 \pm 0.088$, while $c_1 \propto M_\sigma^{-2}$ gives $K_{c_1}^s = -2 K_\sigma^s$. For $\eta(548)$, $M_\eta^2 \approx \frac{4}{3} M_K^2 - \frac{1}{3} M_\pi^2 \implies K_\eta^s \approx 0.52 \pm 0.05$; because Bonn-B uses $g_{\eta NN}^2/4\pi = 3.0$ whereas modern photoproduction/dispersion analyses allow $g_{\eta NN}^2/4\pi \in [0, 3]$, we weight the Bonn-B $\eta$ derivative by $0.5 \pm 0.5$ (yielding $+0.124 \pm 0.124$ on $K_{B_d}^s$ for `vary_ff=True`, $+0.094 \pm 0.094$ for `vary_ff=False`).

### 3. Momentum-Space N$^2$LO Chiral EFT Solver and Resonance Saturation

We solve the momentum-space Lippmann–Schwinger and bound-state equations for the N$^2$LO chiral $NN$ potential of Epelbaum, Glöckle, and Meißner (`nucl-th/0308010`, `arXiv:1301.1738` Sec. III.A) with spectral-function regularization cutoff $\tilde{\Lambda}$ and exponential regulator $f^\Lambda(p) = \exp(-p^6/\Lambda^6)$ across all five N$^2$LO cutoff combinations of `arXiv:1301.1738` Sec. III.B: $(\Lambda, \tilde{\Lambda}) = \{(450,500), (600,500), (550,600), (450,700), (600,700)\}\,\mathrm{MeV}$:
$$T_{l,l'}^{sj}(p', p) = V_{l,l'}^{sj}(p', p) + \sum_{l''} \int_0^\infty \frac{p''^2 dp''}{(2\pi)^3} \, V_{l,l''}^{sj}(p', p'') \frac{m_N}{p^2 - p''^2 + i\epsilon} T_{l'',l'}^{sj}(p'', p).$$
The partial-wave projections of $V(\vec{q}) = V_C(q) + V_S(q)\,\vec{\sigma}_1\cdot\vec{\sigma}_2 + V_T(q)\,(\vec{\sigma}_1\cdot\vec{q})(\vec{\sigma}_2\cdot\vec{q})$ onto $^1S_0$ and coupled $^3S_1\text{--}^3D_1$ are computed on a 64-point mapped Gauss–Legendre momentum grid and 24-point angular grid; effective ranges $r_{1S0}, r_{3S1}$ are extracted via principal-value subtraction at $p_k = 8\,\mathrm{MeV}$. Following `arXiv:1301.1738` Sec. III.B, the quark-mass variation of the five spectroscopic contact LECs $X_I \in \{\tilde{C}_{1S0}, C_{1S0}, \tilde{C}_{3S1}, C_{3S1}, C_{\epsilon 1}\}$ is governed by Bonn-B resonance saturation (`nucl-th/0106007` Appendix B):
$$X_I(m_s) + \delta X_I^{(2+3)}(m_s) = \sum_{M \in \{\sigma,\omega,\rho,\eta,\delta\}} X_I^M\big(M_M(m_s), m_N(m_s)\big) + X_I^{\mathrm{rest}},$$
where $\delta X_I^{(2+3)}$ are the published TPE-induced contact shifts (`arXiv:1301.1738` Sec. III.B). We explicitly quantify a crucial systematic uncertainty in resonance saturation: differentiating the phenomenological on-shell Bonn-B vertex form factors $F_M(0) = (1 - M_M^2/\Lambda_M^2)^{n_M}$ at fixed $\Lambda_M$ (`vary_ff=True`, matching `arXiv:1301.1738`) amplifies $\partial \ln \tilde{C}_\omega / \partial \ln M_\omega$ from $-2.00$ to $-3.74$ and $\partial \ln \tilde{C}_\sigma / \partial \ln M_\sigma$ from $-2.00$ to $-2.60$. We therefore compute both `vary_ff=True` and pure $1/M_M^2$ (`vary_ff=False`) prescriptions.

**Two mandatory benchmarks verify the solver:**
- *Benchmark 1 (light-quark mass $m_q$, `arXiv:1301.1738` Table VI):* Using `vary_ff=True` and the identical $m_q$ inputs of `arXiv:1301.1738`, Fit 3 yields $K_{\mathrm{deut}}^q = -0.823^{+0.22}_{-0.17}$ (published: $-0.86^{+0.24}_{-0.18}$), $K_{a,1S0}^q = +2.44^{+1.50}_{-1.44}$ (published: $+2.3^{+1.6}_{-1.5}$), $K_{a,3S1}^q = +0.304^{+0.07}_{-0.10}$ (published: $+0.32^{+0.08}_{-0.10}$), and without $m_N$ in the LS equation $K_{\mathrm{deut}}^q = -1.070$ (published: $-1.11^{+0.27}_{-0.19}$).
- *Benchmark 2 (Bonn-B Table II & TPE Table II & Hellmann–Feynman):* All 25 Bonn-B entries of `nucl-th/0106007` Table II (= `1301.1738` Table V) match to $< 0.0007\times 10^4$, all 20 TPE entries of `1301.1738` Table II match to $< 0.001$, and $\partial \ln B_d/\partial \ln m_N^{\mathrm{kin}} = \langle T \rangle_d / B_d$ holds to $< 0.005$ across all five cutoffs ($5.290, 6.149, 5.881, 5.328, 6.139$).

**Full 13-parameter Jacobian and variance decomposition for $K_{B_d}^s$ (Fit 3):**
The deuteron fine-tuning produces huge opposing sensitivities to short-range meson masses ($\partial \ln B_d/\partial \ln M_\sigma = -40.02$ [`T`] / $-29.76$ [`F`]; $\partial \ln B_d/\partial \ln M_\omega = +38.15$ [`T`] / $+19.14$ [`F`]; $\partial \ln B_d/\partial \ln M_\rho = +11.23$ [`T`] / $+6.26$ [`F`]), pion-sector scales ($\partial \ln B_d/\partial \ln F_\pi = -10.32$, $\partial \ln B_d/\partial \ln g_A = +7.10$, $\partial \ln B_d/\partial \ln M_\pi = -1.59$), and relativistic $1/m_N^2$ OBE terms in $\rho, \omega$ ($\partial \ln B_d/\partial \ln m_N^{\mathrm{pot}} = +8.08$, exceeding the kinetic term $+5.88$ and completely omitted in `arXiv:2502.15409`). Propagating the full correlated hadronic covariance matrix gives the component breakdown for `FLAG_corrV_ext`:

| Mechanism contributing to $K_{B_d}^s$ | N$^2$LO ChEFT (`vary_ff=True`) | N$^2$LO ChEFT (`vary_ff=False`) |
|---|---:|---:|
| Kinetic nucleon mass $m_N^{\mathrm{kin}}$ (`2502.15409` piece) | $+0.281 \pm 0.040$ | $+0.281 \pm 0.040$ |
| Potential relativistic $m_N^{\mathrm{pot}}$ ($1/m_N^2$ in $\rho, \omega, \eta$) | $+0.386 \pm 0.055$ | $+0.386 \pm 0.055$ |
| Pion sector ($M_\pi + F_\pi$, correlated HPQCD 13A) | $-0.168 \pm 0.797$ | $-0.168 \pm 0.797$ |
| Axial coupling $g_A$ | $0.000 \pm 0.213$ | $0.000 \pm 0.213$ |
| Scalar $\sigma$ ($+ c_1$) | $-0.402 \pm 2.008$ | $-0.299 \pm 1.496$ |
| Vector mesons ($\omega + \rho$, correlated) | $+1.102 \pm 2.012$ | $+0.565 \pm 1.034$ |
| $\eta(548)$ exchange ($K_\eta^s = 0.52$, $g_{\eta NN}^2/4\pi \in [0,3]$) | $+0.124 \pm 0.124$ | $+0.094 \pm 0.094$ |
| $\Delta$-saturated TPE ($c_3, c_4$) | $-0.123 \pm 0.127$ | $-0.123 \pm 0.127$ |
| Cutoff variation (Fits 1–5) | $\pm 0.156$ | $\pm 0.136$ |
| **Total $K_{B_d}^s$** | **$+1.200 \pm 2.971$** | **$+0.737 \pm 2.010$** |

In addition, hidden-strangeness $K\bar{K}$-threshold scalar mesons $a_0(980)$ ($\delta$) and $f_0(980)$ contribute opposing repulsive ($\tilde{C}_{3S1}^{a_0} = +0.070\text{--}+0.094$) and attractive ($\tilde{C}_{3S1}^{f_0} = -0.201$ in Nijm-93, `nucl-th/0106007` Table III) contact forces, while $\phi(1020)$ is OZI-suppressed ($\tilde{C}_{3S1}^\phi = +0.001$). Including $K_{a_0}^s \approx 0.40$ without $f_0(980)$ shifts $K_{B_d}^s$ by $+2.25$ to $+3.78$, confirming that short-range hidden-strangeness physics adds further model uncertainty rather than narrowing the band.

**Resolution of the $50\times$ sign clash:** Substituting Flambaum & Shuryak's (`hep-ph/0212403`) or Flambaum & Munro-Laylim's (`arXiv:2211.03325`) SU(3)-singlet $q\bar{q}$ assumption $K_\sigma^s = 0.33\text{--}0.54$ into our N$^2$LO Jacobian yields $K_{B_d}^s = -9.2$ to $-20.9$, directly explaining their $-13$ to $-17$ estimates. Modern SU(3) IAM ($|K_\sigma^s| \lesssim 0.05$) rules out $K_{B_d}^s \approx -17$ by $>5\sigma$, shifting the central value positive ($+0.74$ to $+1.20$) while leaving a large $\pm 2\text{--}3$ uncertainty dominated by $\sigma, \omega, \rho$, and $F_\pi$.

### 4. Independent Multi-Nucleon Cross-Check (Argonne AV28/AV14/AV18+UIX) and Direct Three-Body Analysis of the $2.5\times$ $^3\mathrm{He}$ Gap in `arXiv:2502.15409`

As a completely independent check that does not use Bonn-B resonance saturation, we apply our modern hadronic inputs ($K_N^s = 0.0478(68)$, $K_\Delta^s = 0.0568(203)$, $K_\pi^s = 0.0427(401)$, $K_V^s = 0.02(4)$) to the published Argonne GFMC/VMC hadron-mass derivatives $\Delta\mathcal{E}(m_H)$ of Flambaum & Wiringa (`arXiv:0709.0077` Tables II–IV), where intermediate-range attraction is driven by explicit $2\pi$/$N\Delta$ dynamics rather than an elementary $\sigma$. All three Argonne Hamiltonians give **quantitatively consistent** central values and error explosions:
- $K_{B_d}^s = +0.578 \pm 0.862$ (AV28), $+0.607 \pm 0.943$ (AV14), $+0.811 \pm 1.709$ (AV18+UIX), vs kinetic-only $+0.413\text{--}+0.426$.
- All light BBN nuclei ($A = 3\text{--}8$) follow coherent ratios $K_{B_A}^s / K_{B_d}^s \approx 0.68\text{--}1.01$ (AV18+UIX: $^3\mathrm{H}$ $+0.76(1.96)$, $^3\mathrm{He}$ $+0.82(2.09)$, $^4\mathrm{He}$ $+0.56(1.48)$, $^5\mathrm{He}$ $+0.62(1.67)$, $^6\mathrm{Li}$ $+0.68(1.77)$, $^7\mathrm{Li}$ $+0.73(1.96)$, $^7\mathrm{Be}$ $+0.77(2.06)$, $^8\mathrm{Be}$ $+0.67(1.81)$).

**Direct three-body calculation of the $2.5\times$ $^3\mathrm{He}$ discrepancy inside `arXiv:2502.15409`:**
In `arXiv:2502.15409` Sec. 3.1, plugging NLEFT's 2N kinetic slopes ($K_{B_d}^{m_N} = 5.276$, $K_{a_s}^{m_N} = 13.437$) into the linearized formula inherited from `arXiv:1012.3840` Eq. (7) via `arXiv:1301.1738` Eq. (5.2) gives $K_{B(^3\mathrm{He})}^{m_N} = 1.41(5.276) + 0.12(13.437) = 9.05 \pm 0.14$ (`eq:KEFT`), which is $2.47\times$ larger than their direct fixed-potential NLEFT calculation $K_{B(^3\mathrm{He})}^{m_N} = 3.662 \pm 0.066$ ($K_{B(^3\mathrm{H})}^{m_N} = 3.477 \pm 0.039$, `eq:K34NLEFT`). To diagnose this discrepancy quantitatively, we perform two self-contained momentum-space three-body calculations in `verify.py`:

1. **Model-independent coupled-channel spin-doublet pionless-EFT STM equations (`nucl-th/9906032` Eqs. (20)–(21)):** Solving the homogeneous two-channel ($^3S_1, ^1S_0$) Skorniakov–Ter-Martirosian integral equation with sharp cutoff $\Lambda$ and $SU(4)$-symmetric three-body force $H_0(\Lambda)/\Lambda^2$ (benchmarked against the 3-boson Efimov period $L_1/L_0 = 22.93$ vs asymptotic $e^{\pi/s_0} = 22.694$, and reproducing Hammer, Phillips, and Platter's `arXiv:0704.3726` unitary-limit ratio $B_3(B_d = 0)/B_3(\text{phys}) = 0.501$, unitary $0.569$), we obtain cutoff-independent fixed-$\Lambda_*$ log-derivatives across $\Lambda = 300\text{--}1200\,\mathrm{MeV}$:
   $$K_{B(^3\mathrm{H})}^{B_d}\big|_{m_N,\Lambda_*} = +0.310, \quad K_{B(^3\mathrm{H})}^{a_s}\big|_{m_N,\Lambda_*} = +0.0615; \qquad K_{B(^3\mathrm{He})}^{B_d}\big|_{m_N,\Lambda_*} = +0.329, \quad K_{B(^3\mathrm{He})}^{a_s}\big|_{m_N,\Lambda_*} = +0.0625.$$
   Including the exact dimensional $m_N$ scaling of $B_3 = \kappa_3^2/m_N$ and $\gamma_t = \sqrt{m_N B_d}$ ($\partial\ln\gamma_t/\partial\ln m_N = \frac{1}{2}(1 + K_{B_d}^{m_N})$) at fixed $\Lambda_*$, NLEFT's 2N slopes give
   $$K_{B_3}^{m_N}\big|_{\text{LO STM},\,\Lambda_*} = K_{B_3}^{B_d}(K_{B_d}^{m_N} + 1) + K_{B_3}^{a_s} K_{a_s}^{m_N} - 1 = +1.77\;(^3\mathrm{H}), \quad +1.90\;(^3\mathrm{He}).$$
   Including iterated NLO effective-range propagator insertions (`arXiv:0704.3726` Eqs. (21)–(22)) at $\Lambda = 200\,\mathrm{MeV}$ yields $K_{B(^3\mathrm{H})}^{B_d} = +0.337$, $K_{B(^3\mathrm{H})}^{a_s} = +0.0778$, $K_{B(^3\mathrm{H})}^{r_t} = +0.436$, $K_{B(^3\mathrm{H})}^{r_s} = +0.409$ (still $\sim 4\times$ below $1.41$, consistent with the Efimov bound $B_3(B_d\to 0)\approx 0.5\,B_3(\text{phys})$).
2. **Fixed-potential 3-body Faddeev model (rank-1 separable Yamaguchi 2N + fixed Gaussian 3N force):** To test fixed-potential $m_N$ scaling in a tractable finite-range potential model (distinct from ab-initio QCD or NLEFT), matching rank-1 separable spin-triplet and spin-singlet Yamaguchi potentials $g_c(k) = (k^2 + \beta_c^2)^{-1}$ to physical $(B_d, a_s)$ and NLEFT's 2N kinetic slopes ($K_{B_d}^{m_N} = \beta_t/\gamma_t = 5.276$, $K_{a_s}^{m_N} = 13.437$) and tuning a fixed separable 3N force ($\Lambda_3 = 300\,\mathrm{MeV}$) to $B(^3\mathrm{H}) = 8.482\,\mathrm{MeV}$, direct kinetic-only $m_N$ variation gives
   $$K_{B(^3\mathrm{H})}^{m_N} = +3.555 \quad (\Lambda_3 = 250\text{--}400\,\mathrm{MeV} \implies +3.581\text{--}+3.527),$$
   agreeing with NLEFT's $+3.477 \pm 0.039$ to **$2.2\%$** (and with an $m_N$-independent Coulomb shift $\Delta E_C = B(^3\mathrm{H}) - B(^3\mathrm{He})$ yielding $K_{B(^3\mathrm{He})}^{m_N} = +3.85\text{--}+3.91$ vs NLEFT's $+3.662 \pm 0.066$). Moreover, because $m_N$ enters the Faddeev kernel strictly multiplying $(\lambda_t, \lambda_s, \lambda_3)$ and in $B_3 = \kappa_3^2/m_N$, $K_{B(^3\mathrm{H})}^{m_N}$ satisfies the exact chain-rule identity (verified to $<10^{-4}$ in `verify.py`):
   $$K_{B(^3\mathrm{H})}^{m_N} = \underbrace{K_{B_3}^{B_d}(K_{B_d}^{m_N} + 1)}_{+0.509 \times 6.276 = +3.20} + \underbrace{K_{B_3}^{a_s} K_{a_s}^{m_N}}_{+0.109 \times 13.437 = +1.47} + \underbrace{K_{B_3}^{\lambda_3}}_{-0.11} - 1 = +3.555.$$
   Across all fixed-potential 3-body models, the Hellmann–Feynman ratio $K_{B(^3\mathrm{H})}^{m_N}/K_{B_d}^{m_N} = (\langle T\rangle_{^3\mathrm{H}}/B_{^3\mathrm{H}})/(\langle T\rangle_d/B_d)$ lies tightly in $0.66\text{--}0.70$ (NLEFT $0.659$, Yamaguchi $0.674$, AV18 $0.682$, AV14 $0.695$). Thus our calculations trace the $2.5\times$ gap in `arXiv:2502.15409` ($9.05$ vs $3.662$) quantitatively to two factors: (i) `arXiv:2502.15409` Eq. (3.7) uses the much larger coefficient $K_{B_3}^{B_d} = 1.41$ quoted from `arXiv:1012.3840` Eq. (7) (printed there with a typo as $\frac{B_2}{B_3}\frac{dB_4}{dB_3} = 1.41$) via `arXiv:1301.1738` Eq. (5.2), which is $2.8\text{--}4.5\times$ larger than both our fixed-$\Lambda_*$ LO/NLO pionless-EFT STM values ($0.31\text{--}0.34$) and our NLEFT-matched Yamaguchi 3N Faddeev value ($0.509$), and (ii) Eq. (3.7) omits the explicit $-1$ kinetic scaling in $B_3 = \kappa_3^2/m_N$ (and $+1$ in $\gamma_t = \sqrt{m_N B_d}$) and fixed-potential 3N-force scaling. For full $m_s$ variations (where short-range interactions and hence $\Lambda_*$ vary simultaneously with $m_N$), we propagate both the literature `1012.3840` scaling and the Argonne AV18+UIX / AV14 $A=2\text{--}8$ derivatives into BBN.

### 5. All 13 BBN Thermal Reaction Rates, BFD $A=5$ Resonance Shifts, and Self-Contained BBN ODE Propagation

We evaluate thermal reaction rates $N_A \langle \sigma v \rangle_r(T) = N_A c \sqrt{8/(\pi \mu_{ab} (k_B T)^3)} \int_0^\infty dE\, E\, \sigma(E) e^{-E/(k_B T)}$ and detailed-balance inverse rates for all 12 primary nuclear reactions plus weak $n \leftrightarrow p$ ($\tau_n$):
1. **$p(n,\gamma)d$ and $d(\gamma,n)p$:** Rupak's (`nucl-th/9911018`, Sec. 3, $Z_d - 1$ expansion) N$^4$LO $E1_V$ + N$^2$LO $M1_V$ cross section (benchmarked against Rupak Table 1 across all 9 energies $1.26\times 10^{-8}\text{--}1.00\,\mathrm{MeV}$ to $\le 8\times 10^{-4}$ relative error), varying $(B_d, a_s, r_0, \rho_d, m_N)$.
2. **Charged, radiative, and neutron-induced reactions:** Published EXFOR rational + Breit–Wigner $S$-factor parameterizations (`arXiv:2502.15409` Appendix B) scaled by entrance/exit Coulomb penetration factors $P_i(x_i)/P_i(x_{i,0})$, $P_f(x_f)/P_f(x_{f,0})$ and phase-space factors $(E+Q)^3/(E+Q_0)^3$ (radiative dipole) or $\sqrt{(E+Q)/(E+Q_0)}$ (strong), extended to all four $A=7$ reactions ($t(\alpha,\gamma)^7\mathrm{Li}$, $^3\mathrm{He}(\alpha,\gamma)^7\mathrm{Be}$, $^7\mathrm{Be}(n,p)^7\mathrm{Li}$, $^7\mathrm{Li}(p,\alpha)^4\mathrm{He}$).
3. **$A=5$ Breit–Wigner resonance shifts $\delta E_r$ (Berengut, Flambaum, and Dmitriev `arXiv:0907.2288`, Sec. III):** Factoring the EXFOR denominators in `arXiv:2502.15409` Table 10 identifies the $3/2^+$ resonances of $^5\mathrm{He}^*$ ($E_r^{(2)} = 49.7\,\mathrm{keV}, \Gamma_r^{(2)} = 80.6\,\mathrm{keV}$, $B_{^5\mathrm{He}^*} = B_d + B_t - E_r^{(2)} = 10.657\,\mathrm{MeV}$) in $t(d,n)^4\mathrm{He}$ and $^5\mathrm{Li}^*$ ($E_r^{(1)} = 217.5\,\mathrm{keV}, \Gamma_r^{(1)} = 259\,\mathrm{keV}$, $B_{^5\mathrm{Li}^*} = B_d + B_{^3\mathrm{He}} - E_r^{(1)} = 9.725\,\mathrm{MeV}$) in $^3\mathrm{He}(d,p)^4\mathrm{He}$. The resonance energy shift is $\delta E_r = \delta B_d + \delta B_{t/^3\mathrm{He}} - \delta B_{^5\mathrm{He}^*/^5\mathrm{Li}^*}$. Following `arXiv:0907.2288` Sec. III (using experimental ground-state binding energies $B_{^5\mathrm{He}} = 27.41\,\mathrm{MeV}$ from `arXiv:0709.0077` Table I and $B_{^5\mathrm{Li}} = 26.33\,\mathrm{MeV}$ from `arXiv:0907.2288`, with mirror sensitivity $K_{^5\mathrm{Li}} \approx K_{^5\mathrm{He}}$; benchmarked in `verify.py` to reproduce BFD's light-quark values $K_{^5\mathrm{He}^*}^q = -3.19/-2.21$ and $K_{^5\mathrm{Li}^*}^q = -3.35/-2.29$), we parameterize the continuum between BFD's two extremal prescriptions by $\alpha \in [0, 1]$:
   $$\frac{\partial E_r}{\partial \ln m_s} = B_d K_{B_d}^s + B_{t/^3\mathrm{He}} K_{B_{t/^3\mathrm{He}}}^s - B_{5,\mathrm{eff}}(\alpha)\,K_{B(^5\mathrm{He})}^s, \qquad B_{5,\mathrm{eff}}(\alpha) = (1 - \alpha)\,B_{5^*} + \alpha\,B_{5,\mathrm{g.s.}},$$
   where $\alpha = 0$ is BFD's **minimum** case (equal fractional sensitivity $K_{5^*} = K_{5,\mathrm{g.s.}}$), $\alpha = 1$ is BFD's **maximum** case (equal absolute shift $\delta E_{5^*} = \delta E_{5,\mathrm{g.s.}}$), and $\alpha = 1/2$ is BFD's **recommended conservative midpoint average** (with half-spread $\Delta\alpha = \pm 1/2$ defining the correlated resonance-prescription systematic uncertainty $\sigma_{\mathrm{pres}}$). Using our AV18+UIX inputs and numerical rate derivatives $\partial \ln \langle \sigma v \rangle / \partial E_r = +14.67\,\mathrm{MeV}^{-1}$ ($+7.86$ at $T_9=0.3$) for $t(d,n)^4\mathrm{He}$ and $-0.60\,\mathrm{MeV}^{-1}$ ($-6.30$ at $T_9=0.3$) for $^3\mathrm{He}(d,p)^4\mathrm{He}$, we obtain:

   | BFD Prescription (AV18+UIX) | $\partial E_r^{(2)}/\partial\ln m_s$ [MeV] | $\partial E_r^{(1)}/\partial\ln m_s$ [MeV] | $t(d,n)^4\mathrm{He}$ ($T_9=0.8$) | $^3\mathrm{He}(d,p)^4\mathrm{He}$ ($T_9=0.8$) | $^3\mathrm{He}(d,p)^4\mathrm{He}$ ($T_9=0.3$) |
   |---|---:|---:|---:|---:|---:|
   | No $\delta E_r$ | $0$ | $0$ | $+0.12 \pm 0.61$ | $+0.13 \pm 0.73$ | $+0.09 \pm 0.74$ |
   | Min ($\alpha=0$, equal frac.) | $+1.63 \pm 2.65$ | $+2.04 \pm 3.73$ | $+24.06 \pm 39.47$ | $-1.09 \pm 1.50$ | $-12.78 \pm 22.77$ |
   | **BFD avg ($\alpha=1/2$, had $\oplus$ pres)** | **$-3.59 \pm 11.32 \pm 5.22$** | **$-3.14 \pm 10.11 \pm 5.18$** | **$-52.57 \pm 165.41 \pm 76.63$ ($= \pm 182.29$)** | **$+2.01 \pm 6.78 \pm 3.10$ ($= \pm 7.46$)** | **$+19.86 \pm 64.48 \pm 32.64$ ($= \pm 72.27$)** |
   | Max ($\alpha=1$, equal abs.) | $-8.82 \pm 25.28$ | $-8.31 \pm 23.95$ | $-129.20 \pm 370.19$ | $+5.10 \pm 15.07$ | $+52.49 \pm 151.70$ |

   Moving from the minimum case to the BFD recommended average flips the sign of $\partial E_r / \partial \ln m_s$ for both $A=5$ resonances, shifting $t(d,n)^4\mathrm{He}$ from $+24.1$ to $-52.6$, flipping $^3\mathrm{He}(d,p)^4\mathrm{He}$ from $-1.09$ to $+2.01$ at $T_9=0.8$ (and $-12.8$ to $+19.9$ at $T_9=0.3$), and flipping the primordial $^3\mathrm{He/H}$ sensitivity from $+5.76 \pm 10.77$ to $-10.03 \pm 31.44\,(\text{had}) \pm 15.79\,(\text{pres}) = -10.03 \pm 35.18$ (note that treating $\alpha \sim \mathrm{Uniform}[0,1]$ with the exact bilinear cross-variance $\mathrm{Var}(\alpha)\mathrm{Var}(\Delta)$ would widen the total $^3\mathrm{He/H}$ error further to $\pm 40.8$). Meanwhile $Y_P$ is virtually invariant ($\sigma_{\mathrm{pres}} = 0.001$).
4. **Weak $n \leftrightarrow p$ and $\tau_n$:** Full six-channel thermal Fermi–Dirac weak rates with Coulomb Fermi factor normalized to PDG 2024 $\tau_n = 878.4\,\mathrm{s}$ ($\partial \ln \tau_n/\partial \ln g_A = -1.662$, $\partial \ln \tau_n/\partial \ln Q_N = -6.519$ from the numerical phase-space integral).
5. **12-reaction + weak BBN ODE network:** Integrating the stiff 8-species network ($n, p, d, t, ^3\mathrm{He}, ^4\mathrm{He}, ^7\mathrm{Li}, ^7\mathrm{Be}$) with full $e^\pm$ thermodynamics, $N_{\mathrm{eff}} = 3.044$, $\eta_B = 6.13\times 10^{-10}$, and an analytical Jacobian (`Radau`, `rtol=1e-9`) reproduces Standard BBN ($Y_P = 0.24542$, $\mathrm{D/H} = 2.510\times 10^{-5}$, $^3\mathrm{He/H} = 1.087\times 10^{-5}$, $^7\mathrm{Li/H} = 4.842\times 10^{-10}$, baryon conservation $1.000000000000$), matches `arXiv:1301.1738` Table VII, and reproduces `arXiv:2502.15409` Tables 4–5 (`PRyMordial` flag `(0,0)` $1\sigma$ PDG $\mathrm{D/H}$ width $\Delta \delta_{m_N} = 0.00099$ vs published $0.00099$; flag `(0,1)` $0.00062$ vs $0.00061$).

Propagating the numerical $4 \times 14$ BBN ODE Jacobian with the correlated hadronic and resonance-prescription covariances yields the primordial abundance sensitivities in `## Result`. While the central interaction-corrected sensitivity $|\partial \ln(\mathrm{D/H})/\partial\ln m_s| \approx 3.4\text{--}9.0$ is $3\text{--}8\times$ larger than `arXiv:2502.15409`'s $-1.10$, the correlated $1\sigma$ uncertainty is $\pm 6.5\text{--}22.4$ (and $\pm 0.69\text{--}2.13$ on $Y_P$ vs central $+0.43\text{--}+0.86$), straddling zero across every nuclear framework. Requiring $|K_{B_d}^s|/\sigma(K_{B_d}^s) \ge 3$ sets concrete lattice-QCD precision targets: $|\Delta \sigma_{B; s,d}| \le 0.19\,\mathrm{MeV}$ (at the $+0.252$ kinetic baseline) to $\le 0.55\text{--}0.89\,\mathrm{MeV}$ (at the $+0.74\text{--}+1.20$ interaction central values), or $|\Delta K_{\sigma,\omega}^s| \le 0.002\text{--}0.013$ in resonance-saturated EFT.

## Verification

All analytical identities, benchmarks, exact sharp-cutoff pionless-EFT numerics, N$^2$LO chiral EFT calculations, Argonne cross-checks, 3-body STM and fixed-potential Yamaguchi Faddeev calculations, Rupak and EXFOR thermal reaction-rate sensitivities across all three BFD $A=5$ resonance prescriptions, and the 12-reaction + weak BBN ODE solver are implemented in the standalone script `verify.py` (Python 3 stdlib + `numpy` + `scipy` only, zero network calls). Running:
```bash
OMP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 MKL_NUM_THREADS=2 python3 verify.py
```
exits with code `0` in `103.42 s` (`124.80 s` with default thread settings) with all assertions passing. Key verbatim output:
```text
==============================================================================
SECTION 1: SCALE-SETTING, SU(3) ChPT / FLAG 2024 INPUTS, & PIONLESS-EFT RG
==============================================================================
1-loop RG decoupling exponent (Nf=3 -> Nf=2): 1 - b0^(3)/b0^(2) = 0.068966 = 2/29
HPQCD 13A -> FLAG 2024 running check: L4(770)=+0.091e-3 (FLAG +0.09), L6(770)=+0.155e-3 (FLAG +0.16)
Exact HPQCD 13A correlations: rho(L4, L6) = +0.9070  =>  rho(K_pi^s, K_Fpi^s) = +0.1341
Exact mu-invariance verified (|diff| < 1e-14 across mu = 0.548, 0.770, 1.000 GeV):
  K_pi^s  = +0.0427 +- 0.0378 (LEC) +- 0.0136 (F0/Fpi) = +0.0427 +- 0.0401
  K_Fpi^s = +0.0097 +- 0.0756 (LEC) +- 0.0031 (F0/Fpi) = +0.0097 +- 0.0762
  K_N^s (FLAG 2024 Nf=2+1)   = 0.0478 +- 0.0068  (Nf=2+1+1: 0.0437 +- 0.0094)
  K_Delta^s (Ren et al. 1307)= 0.0568 +- 0.0203

Fixed-C0 Pionless-EFT sharp-cutoff kinetic derivative d ln B_d / d ln m_N |_(C0 fixed):
  Lambda [MeV]   Exact(an)  Exact(num)   <T>_d/B_d  Asymp(full)  Trunc(-3+4L/pg)
         200.0     +4.3677     +4.3677     +4.3677      +4.1930          +2.5719
         450.0    +11.2373    +11.2373    +11.2373     +11.1579          +9.5368
         600.0    +15.3965    +15.3965    +15.3965     +15.3368         +13.7157
        1000.0    +26.5166    +26.5166    +26.5166     +26.4806         +24.8595

==============================================================================
SECTION 2: BONN-B RESONANCE SATURATION & TPE LEC BENCHMARKS
==============================================================================
TPE-induced LECs (arXiv:1301.1738 Table II): ALL 20 entries verified to < 0.001.
Bonn-B resonance saturation (nucl-th/0106007 Table II = 1301.1738 Table V):
  ALL 25 entries reproduced to 3 decimals (max |diff| = 0.0007 x 10^4).

==============================================================================
SECTION 3: N^2LO CHIRAL EFT NN SOLVER, BENCHMARKS, AND FULL m_s RESPONSE
==============================================================================
Feynman-Hellmann kinetic check across all 5 N^2LO cutoffs:
  fit 1 (450,500) : <T>/B_d = 5.290, dlnBd/dlnmN_kin = 5.290, P_D=3.54%, r1S0=2.678, r3S1=1.723
  fit 2 (600,500) : <T>/B_d = 6.149, dlnBd/dlnmN_kin = 6.149, P_D=4.59%, r1S0=2.663, r3S1=1.716
  fit 3 (550,600) : <T>/B_d = 5.881, dlnBd/dlnmN_kin = 5.881, P_D=4.40%, r1S0=2.678, r3S1=1.720
  fit 4 (450,700) : <T>/B_d = 5.328, dlnBd/dlnmN_kin = 5.328, P_D=3.62%, r1S0=2.699, r3S1=1.732
  fit 5 (600,700) : <T>/B_d = 6.139, dlnBd/dlnmN_kin = 6.139, P_D=4.72%, r1S0=2.703, r3S1=1.730

Benchmark 1 vs Berengut et al. (arXiv:1301.1738 Table VI, light quark m_q, Fit 3):
  K_deut^q : ours = -0.823 (+0.22/-0.17)  | pub = -0.86 (+0.24/-0.18)
  K_a1S0^q : ours = +2.44 (+1.50/-1.44)  | pub = +2.3 (+1.6/-1.5)
  K_a3S1^q : ours = +0.304 (+0.07/-0.10)  | pub = +0.32 (+0.08/-0.10)
  no m_LS  : K_deut^q = -1.070 | pub = -1.11 (+0.27/-0.19)

N^2LO Chiral EFT strange-quark sensitivities (Fit 3 central +- hadronic +- cutoff):
  FLAG_corrV_ext   [vary_ff=True ]: K_Bd^s = +1.200 +- 2.971, K_a1S0^s =  +3.20 +- 8.03, K_a3S1^s = -0.519 +- 1.231, rho(Bd,a1)=+0.91
  FLAG_corrV_ext   [vary_ff=False]: K_Bd^s = +0.737 +- 2.010, K_a1S0^s =  +1.88 +- 5.64, K_a3S1^s = -0.326 +- 0.827, rho(Bd,a1)=+0.81
  FLAG_rawIAM_ext  [vary_ff=True ]: K_Bd^s = +1.275 +- 1.313, K_a1S0^s =  +3.36 +- 3.22, K_a3S1^s = -0.548 +- 0.538, rho(Bd,a1)=+0.48
  FLAG_rawIAM_ext  [vary_ff=False]: K_Bd^s = +0.998 +- 1.010, K_a1S0^s =  +2.79 +- 2.07, K_a3S1^s = -0.432 +- 0.410, rho(Bd,a1)=-0.02

==============================================================================
SECTION 4: INDEPENDENT MULTI-NUCLEON CROSS-CHECK (ARGONNE AV28/AV14/AV18+UIX)
==============================================================================
AV28 (d):   K_Bd^s = +0.578 +- 0.862  (kin only: +0.426)
Nucleus     AV18+UIX K_B^s         AV14 K_B^s   AV18 kin  NLEFT 2502 kin
d       +0.811 +-  1.709    +0.607 +-  0.943     +0.426            +0.252
3H      +0.763 +-  1.958    +0.565 +-  1.201     +0.290            +0.166
3He     +0.817 +-  2.091    +0.605 +-  1.280     +0.313            +0.175
4He     +0.555 +-  1.482    +0.421 +-  0.964     +0.191            +0.081
5He     +0.624 +-  1.667    +0.483 +-  1.106     +0.216         (omitted)
6Li     +0.676 +-  1.774    +0.531 +-  1.184     +0.245         (omitted)
7Li     +0.730 +-  1.962    +0.596 +-  1.377     +0.251         (omitted)
7Be     +0.766 +-  2.061    +0.627 +-  1.452     +0.263         (omitted)
8Be     +0.674 +-  1.811    +0.547 +-  1.265     +0.230         (omitted)

------------------------------------------------------------------------------
SECTION 4B: 3-BODY STM & FIXED-POTENTIAL FADDEEV ANALYSIS OF 2502.15409 3He GAP
------------------------------------------------------------------------------
3-boson Efimov benchmark: L1/L0 = 22.931 (asymptotic exp(pi/s0) = 22.694)
Coupled-channel LO pionless-EFT STM (fixed Lambda_*, nucl-th/9906032):
  3H  Lam= 300.0 MeV: H0=+0.1939, K_B3^Bd=+0.3157, K_B3^as=+0.0596 => K_B3^mN(NLEFT 2N, fixed L*)=+1.782
  3H  Lam= 600.0 MeV: H0=-0.4289, K_B3^Bd=+0.3101, K_B3^as=+0.0615 => K_B3^mN(NLEFT 2N, fixed L*)=+1.773
  3H  Lam=1200.0 MeV: H0=-1.9516, K_B3^Bd=+0.3109, K_B3^as=+0.0615 => K_B3^mN(NLEFT 2N, fixed L*)=+1.778
  Unitary benchmark (Lam=600): B3(Bd=0)/B3(phys) = 0.501, B3(unitary)/B3(phys) = 0.569 (cf. 0704.3726 ~0.5)
  3He Lam= 600.0 MeV: H0=-0.5031, K_B3^Bd=+0.3286, K_B3^as=+0.0625 => K_B3^mN(NLEFT 2N, fixed L*)=+1.902
  NLO-range (Lam=200): K_B3^Bd=+0.3373, K_B3^as=+0.0778, K_B3^rt=+0.436, K_B3^rs=+0.409

Exact fixed-potential 3-body Faddeev (Yamaguchi 2N + 3N matched to NLEFT K_Bd=5.276, K_as=13.437):
  3H (Lam3=300 MeV): K_B3H^mN = +3.555 (NLEFT: +3.477+-0.039; 2.2% agreement; Lam3=250..400 -> +3.581..+3.527)
  Exact decomposition: +0.509*(5.276+1) + +0.109*13.437 + (-0.113) - 1 = +3.555
  3He (mN-indep. Coulomb shift): K_B3He^mN = +3.85 (NLEFT B-ratio) to +3.91 (expt B-ratio), vs NLEFT +3.662+-0.066
  Ratio K_B3H^mN/K_Bd^mN: Yamaguchi 0.674, NLEFT 0.659, AV18 0.682, AV14 0.695 (vs 2502.15409 eq:KEFT 9.05/5.276 = 1.715)

==============================================================================
SECTION 5: RUPAK (2000) BENCHMARK, BFD A=5 RESONANCES & ALL 13 BBN RATES
==============================================================================
Rupak (2000, nucl-th/9911018) Table 1 benchmark: ALL 9 energies matched (max rel err = 8.00e-04).
BFD (arXiv:0907.2288 Sec. III) A=5 light-quark benchmark: K_5He*(max/avg)=-3.19/-2.21 (pub -3.19/-2.21), K_5Li*(max/avg)=-3.35/-2.29 (pub -3.35/-2.29).

A=5 resonant rate sensitivities d ln(Rate)/d ln(m_s) across BFD prescriptions (AV18+UIX):
  T9=0.8 min (a=0)       : t(d,n)4He =   +24.06 +-  39.47 | 3He(d,p)4He =   -1.09 +-   1.50
  T9=0.8 BFD avg (a=0.5) : t(d,n)4He =   -52.57 +- 165.41 | 3He(d,p)4He =   +2.01 +-   6.78
  T9=0.8 max (a=1)       : t(d,n)4He =  -129.20 +- 370.19 | 3He(d,p)4He =   +5.10 +-  15.07
  T9=0.8 BFD avg total t(d,n)4He  :   -52.57 +- 165.41 (had) +- 76.63 (pres) =   -52.57 +- 182.29
  T9=0.8 BFD avg total 3He(d,p)4He:    +2.01 +-   6.78 (had) +-  3.10 (pres) =    +2.01 +-   7.46
  T9=0.3 BFD avg total t(d,n)4He  :   -28.12 +-  88.30 (had) +- 41.04 (pres) =   -28.12 +-  97.37
  T9=0.3 BFD avg total 3He(d,p)4He:   +19.86 +-  64.48 (had) +- 32.64 (pres) =   +19.86 +-  72.27

Thermal reaction-rate sensitivities d ln(Rate)/d ln(m_s) at T9 = 0.8 (BFD avg for +dEr):
Reaction      2502.15409 (0,0)       N2LO ChEFT(F)    AV18+UIX(no dEr)    AV18+UIX(BFD avg)
npdg           +0.690 +- 0.098      +2.31 +-   6.70    +2.93 +-   7.89     +2.93 +-   7.89
dpg            +0.360 +- 0.051      +4.22 +-  11.48    +2.32 +-   6.50     +2.32 +-   6.50
ddn            -0.034 +- 0.005      +0.87 +-   2.52    +0.32 +-   1.24     +0.32 +-   1.24
ddp            -0.032 +- 0.005      +1.01 +-   2.90    +0.34 +-   1.31     +0.34 +-   1.31
tpg            +0.074 +- 0.011      +0.94 +-   2.72    +1.33 +-   3.79     +1.33 +-   3.79
he3np          +0.016 +- 0.002      +0.83 +-   2.33    +0.12 +-   0.42     +0.12 +-   0.42
tdn            -0.084 +- 0.012      +0.05 +-   0.40    +0.12 +-   0.61    -52.57 +- 182.29
he3dp          -0.112 +- 0.016      +0.08 +-   0.55    +0.13 +-   0.73     +2.01 +-   7.46
tag             (omitted)            (A=7 n/a)         +7.05 +-  20.45     +7.05 +-  20.45
he3ag           (omitted)            (A=7 n/a)        +10.29 +-  30.00    +10.29 +-  30.00
be7np           (omitted)            (A=7 n/a)         -0.16 +-   0.34     -0.16 +-   0.34
li7pa           (omitted)            (A=7 n/a)         -0.01 +-   0.36     -0.01 +-   0.36
dg_np(rev)     -7.380 +- 1.052     -21.40 +-  58.37   -23.16 +-  47.25    -23.16 +-  47.25
1/tau_n         (omitted)         +0.00 +-   0.20    +0.00 +-   0.20     +0.00 +-   0.20

==============================================================================
SECTION 6: 12-REACTION BBN ODE NETWORK, BENCHMARKS, AND COSMOLOGICAL BOUNDS
==============================================================================
SBBN Benchmark: Y_P=0.24542, D/H=2.5103e-05, 3He/H=1.0868e-05, 7Li/H=4.8421e-10, sum(A*Y)=1.000000000000
Benchmark vs 2502.15409 Tabs. 4-5 (PRyMordial):
  (0,0) NLEFT   : dln(D/H)/dlnmN = -23.01 (1sig width 0.00099 vs pub 0.00099), dln(Yp)/dlnmN = +3.64 (width 0.00672 vs pub 0.00646)
  (0,1) Pionless: dln(D/H)/dlnmN = -36.89 (1sig width 0.00062 vs pub 0.00061)

Primordial abundance sensitivities d ln(Y_a) / d ln(m_s / Lambda_QCD^(3)):
Model                                            D/H              3He/H              Y_P               7Li/H
AV18+UIX (+dEr, BFD min a=0)        -3.87 +-   9.89    +5.76 +-  10.77  +0.571 +- 1.227   +28.43 +-  71.98
AV18+UIX (+dEr, BFD avg a=0.5)      -5.68 +-  14.82   -10.03 +-  35.18  +0.573 +- 1.231   +17.65 +-  44.51
  -> breakdown (had / pres)       (14.71 /  1.80)    (31.44 / 15.79)    (1.231 / 0.001)    (43.19 / 10.77)
AV18+UIX (+dEr, BFD max a=1)        -7.48 +-  19.53   -25.82 +-  73.64  +0.574 +- 1.234    +6.88 +-  14.41
AV14     (+dEr, BFD avg a=0.5)      -4.30 +-   9.47    -8.56 +-  27.37  +0.428 +- 0.689   +15.63 +-  32.89
  -> breakdown (had / pres)       ( 9.36 /  1.40)    (24.49 / 12.22)    (0.689 / 0.001)    (31.81 /  8.34)

ALL VERIFICATION ASSERTIONS PASSED (total runtime: 103.42 s)
```

## Sources

All sources below were directly downloaded and inspected from arXiv:
- U.-G. Meißner, B. C. Metsch, and H. Meyer, *Bounds on variations of the strange quark mass from Big Bang nucleosynthesis*, JHEP 06 (2025) 244, [arXiv:2502.15409](https://arxiv.org/abs/2502.15409): Secs. 2–4, Tables 1–5, Appendix B (`parameterizations.tex`, Tables 9–12).
- J.-P. Uzan, *Varying constants, Gravitation and Cosmology*, Living Rev. Relativ. 14 (2011) 2, [arXiv:1009.5514](https://arxiv.org/abs/1009.5514), and *Fundamental constants: from measurement to the universe, a window on gravitation and cosmology*, Living Rev. Relativ. 28 (2025) 6, [arXiv:2410.07281](https://arxiv.org/abs/2410.07281).
- J. C. Berengut, E. Epelbaum, V. V. Flambaum, C. Hanhart, U.-G. Meißner, J. Nebreda, and J. R. Peláez, *Varying the light quark mass: impact on the nuclear force and Big Bang nucleosynthesis*, Phys. Rev. D 87 (2013) 085018, [arXiv:1301.1738](https://arxiv.org/abs/1301.1738): Secs. II–VI, Tables I–VIII.
- V. V. Flambaum and R. B. Wiringa, *Dependence of nuclear binding on hadronic mass variation*, Phys. Rev. C 76 (2007) 054002, [arXiv:0709.0077](https://arxiv.org/abs/0709.0077): Secs. III–IV, Tables I–V.
- E. Epelbaum, U.-G. Meißner, W. Glöckle, and C. Elster, *Resonance saturation for four-nucleon operators*, Phys. Rev. C 65 (2002) 044001, [arXiv:nucl-th/0106007](https://arxiv.org/abs/nucl-th/0106007) (`DOI:10.1103/PhysRevC.65.044001`): Sec. 3, Appendix B, Tables I–III.
- E. Epelbaum, W. Glöckle, and U.-G. Meißner, *Improving the convergence of the chiral expansion for nuclear forces. II. Low phases and the deuteron*, Eur. Phys. J. A 19 (2004) 401, [arXiv:nucl-th/0308010](https://arxiv.org/abs/nucl-th/0308010) (`DOI:10.1140/epja/i2003-10129-8`).
- Y. Aoki et al. [FLAG Collaboration], *FLAG Review 2024*, [arXiv:2411.04268](https://arxiv.org/abs/2411.04268) (`DOI:10.1103/nfzp-p5dn`): Summary Table 5 ($L_4^r, L_6^r, F_0$), *Strong coupling $\alpha_s$* section ($\Lambda_{\overline{\mathrm{MS}}}^{(3)} = 338(10)\,\mathrm{MeV}$), *Nucleon matrix elements* section ($\sigma_s, g_A^{u-d}$).
- R. J. Dowdall et al. [HPQCD Collaboration], *$V_{us}$ from $\pi$ and $K$ decay constants in full lattice QCD with physical $u, d, s$ and $c$ quarks*, Phys. Rev. D 88 (2013) 074504, [arXiv:1303.1670](https://arxiv.org/abs/1303.1670) (`DOI:10.1103/PhysRevD.88.074504`): Sec. III ($L_4^r, L_6^r, 2L_6^r - L_4^r$).
- J. Nebreda and J. R. Peláez, *Strange and non-strange quark mass dependence of elastic light resonances from SU(3) Unitarized Chiral Perturbation Theory to one loop*, Phys. Rev. D 81 (2010) 054035, [arXiv:1001.5237](https://arxiv.org/abs/1001.5237) (`DOI:10.1103/PhysRevD.81.054035`): Secs. II and IV.
- P. F. Bedaque, H.-W. Hammer, and U. van Kolck, *Effective Theory of the Triton*, Nucl. Phys. A 676 (2000) 357, [arXiv:nucl-th/9906032](https://arxiv.org/abs/nucl-th/9906032): Sec. 3, Eqs. (20)–(21) (coupled spin-doublet STM equations).
- E. Braaten and H.-W. Hammer, *An Infrared Renormalization Group Limit Cycle in QCD*, Phys. Rev. Lett. 91 (2003) 102002, [arXiv:nucl-th/0303038](https://arxiv.org/abs/nucl-th/0303038).
- L. Platter, H.-W. Hammer, and U.-G. Meißner, *On the correlation between the binding energies of the triton and the $\alpha$-particle*, Phys. Lett. B 607 (2005) 254, [arXiv:nucl-th/0409040](https://arxiv.org/abs/nucl-th/0409040).
- H.-W. Hammer, D. R. Phillips, and L. Platter, *Pion-mass dependence of three-nucleon observables*, Eur. Phys. J. A 32 (2007) 335, [arXiv:0704.3726](https://arxiv.org/abs/0704.3726): Secs. 3–4 (NLO/N$^2$LO pionless-EFT propagator and unitary-limit triton binding).
- P. F. Bedaque, T. Luu, and L. Platter, *Quark mass variation constraints from Big Bang nucleosynthesis*, Phys. Rev. C 83 (2011) 045803, [arXiv:1012.3840](https://arxiv.org/abs/1012.3840).
- J. C. Berengut, V. V. Flambaum, and V. F. Dmitriev, *Effect of quark-mass variation on big bang nucleosynthesis*, Phys. Lett. B 683 (2010) 114, [arXiv:0907.2288](https://arxiv.org/abs/0907.2288): Sec. III ($A=5$ resonance shifts: minimum, equal-absolute-shift, and recommended average prescriptions).
- T. Dent, S. Stern, and C. Wetterich, *Primordial nucleosynthesis as a probe of fundamental physics parameters*, Phys. Rev. D 76 (2007) 063513, [arXiv:0705.0696](https://arxiv.org/abs/0705.0696) (`DOI:10.1103/PhysRevD.76.063513`): Table I.
- G. Rupak, *Precision calculation of $np \to d\gamma$ cross section for Big-Bang nucleosynthesis*, Nucl. Phys. A 678 (2000) 405, [arXiv:nucl-th/9911018](https://arxiv.org/abs/nucl-th/9911018) (`DOI:10.1016/S0375-9474(00)00323-7`): Sec. 3, Table 1.
- E. Chang et al. [NPLQCD Collaboration], *Nuclear modification of scalar, axial and tensor charges from lattice QCD*, Phys. Rev. Lett. 120 (2018) 152002, [arXiv:1712.03221](https://arxiv.org/abs/1712.03221) (`DOI:10.1103/PhysRevLett.120.152002`): Table II ($\sigma_{B; s,d}, \sigma_{B; s,^3\mathrm{He}}$).
- C. Körber, A. Nogga, and J. de Vries, *First-principle calculations of dark matter scattering off light nuclei*, Phys. Rev. C 96 (2017) 035805, [arXiv:1704.01150](https://arxiv.org/abs/1704.01150) (`DOI:10.1103/PhysRevC.96.035805`), and J. de Vries, C. Körber, A. Nogga, and S. Shain, *Dark matter scattering off $^4$He in chiral effective field theory*, Eur. Phys. J. C 84 (2024) 1138, [arXiv:2310.11343](https://arxiv.org/abs/2310.11343) (`DOI:10.1140/epjc/s10052-024-13477-z`).
- X.-L. Ren, L. S. Geng, and J. Meng, *Decuplet baryon masses in covariant baryon chiral perturbation theory*, Phys. Rev. D 89 (2014) 054034, [arXiv:1307.1896](https://arxiv.org/abs/1307.1896) (`DOI:10.1103/PhysRevD.89.054034`): Table VI ($\sigma_{s\Delta}$).
- F. Hermsen, T. Isken, D. Thoma, and M. F. M. Lutz, *How much strangeness is needed for the axial-vector form factor of the nucleon?*, [arXiv:2402.04905](https://arxiv.org/abs/2402.04905): Table 4.
- V. V. Flambaum and E. V. Shuryak, *Dependence of hadronic properties on quark masses and constraints on their cosmological variation*, Phys. Rev. D 67 (2003) 083507, [arXiv:hep-ph/0212403](https://arxiv.org/abs/hep-ph/0212403) (`DOI:10.1103/PhysRevD.67.083507`).
- V. V. Flambaum and P. Munro-Laylim, *Space-time variation of the $s$ and $c$ quark masses*, Phys. Rev. D 107 (2023) 015004, [arXiv:2211.03325](https://arxiv.org/abs/2211.03325) (`DOI:10.1103/PhysRevD.107.015004`).

## Comparison with known results

No independent earlier Physics Commons submissions exist for PC-2485 (this revision addresses the reviewer requests on Issue `#12768`). Comparing directly against the published literature:

| Study | Method & Scope | $K_{B_d}^s$ | BBN rates varied | Key BBN conclusion |
|---|---|---|---|---|
| Flambaum & Shuryak (`hep-ph/0212403`) | Walecka model, SU(3)-singlet $K_\sigma^s = 0.54$ | $\approx -17$ | $B_d$ proxy only | $|\delta m_s/m_s| < 0.6\%$ (ruled out by SU(3) IAM) |
| Flambaum & Munro-Laylim (`arXiv:2211.03325`) | Walecka model, $K_\sigma^s = 0.33, \sigma_s = 53\,\mathrm{MeV}$ | $\approx -13$ | $B_d$ proxy only | $|\delta m_s/m_s| < 0.18\%$ (ruled out by SU(3) IAM) |
| Berengut et al. (`arXiv:1301.1738`) | N$^2$LO ChEFT + Bonn-B; $K_R^s$ tabulated only | *Not computed* | *Not computed for $m_s$* | Stopped before $m_s \to NN$/BBN |
| Meißner, Metsch, Meyer (`arXiv:2502.15409`) | Kinetic $m_N$ only (NLEFT/SW), fixed $V$ | $+0.252 \pm 0.036$ | 8 rates ($A \le 4$), no $\delta E_r$, no weak/$A=7$ | $|\Delta m_s/m_s| \le 5.1\%$ (cutoff-dependent, omits interaction uncertainty) |
| **This work** | **N$^2$LO ChEFT + Bonn-B (5 cutoffs) & Argonne AV28/AV14/AV18+UIX, FLAG 2024 + correlated SU(3) ChPT + IAM** | **$+0.74 \pm 2.01$ (`F`) / $+1.20 \pm 2.97$ (`T`); AV28/14/18: $+0.58(86)$ to $+0.81(1.71)$** | **All 13 rates (+ $d(\gamma,n)p$, $A=7$, weak $n\leftrightarrow p$, $^5\mathrm{He}^*/^5\mathrm{Li}^*$ BFD-averaged $\delta E_r$) in full BBN ODE** | **Central $K_{B_d}^s$ is $2.3\text{--}4.8\times$ larger than `2502.15409`, but interaction uncertainty ($24\text{--}82\times$ wider) straddles $0$ within $1\sigma$; no model-independent finite linear bound on $|\delta m_s/m_s|$ until $|\Delta \sigma_{B;s,d}| \le 0.2\text{--}0.9\,\mathrm{MeV}$** |

In particular, our work: (1) demonstrates the explicit cutoff dependence of `arXiv:2502.15409`'s fixed-potential kinetic response (verified both via sharp-cutoff LO pionless EFT and across N$^2$LO ChEFT/Argonne Hamiltonians) and diagnoses its $2.5\times$ internal NLEFT-vs-Eq. (3.7) $^3\mathrm{He}$ gap via direct coupled-channel 3-body STM and NLEFT-matched Yamaguchi Faddeev model calculations; (2) completes the strange-quark propagation that `arXiv:1301.1738` deferred, cross-checked independently with Argonne AV28/AV14/AV18+UIX and QCD Feynman–Hellmann $\sigma_{B; s,d}$ vs NPLQCD; (3) quantitatively resolves the $50\times$ sign clash between `arXiv:2502.15409` and Walecka estimates; and (4) extends the BBN thermal rate and network calculation from 8 kinetic-only reactions to all 13 primary reactions including $A=5$ resonance shifts with the full Berengut–Flambaum–Dmitriev (`arXiv:0907.2288`, Sec. III) min/avg/max prescriptions and uncertainties, $A=7$ capture/burning, and weak $n\leftrightarrow p/\tau_n$ variations.
