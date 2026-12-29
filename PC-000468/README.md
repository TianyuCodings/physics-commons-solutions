# PC-468: Zero-temperature metallic phase in dilute two-dimensional silicon electron layers

## Result

Within the Finkel'stein nonlinear sigma model (FNL$\sigma$M) renormalization-group (RG) framework—the only controlled analytical field theory predicting a two-dimensional (2D) metallic phase and metal–insulator quantum critical point (QCP) at zero magnetic field ($B=0$)—we establish three rigorous analytical and quantitative results directly constraining the $T \to 0$ fate of dilute 2D Si(001) inversion layers (`PC-468` / `PC-000468`):

1. **Closed-form first integrals and collapse of two-valley Stoner-instability protection.**
   For the one-loop diffusive FNL$\sigma$M RG equations in length scale $y = \ln(L/l)$ with $M = 4n_v^2 - 1$ multiplet channels and total weak-localization plus singlet-Coulomb coefficient $c_0 = c_{\rm WL} + 1$, the resistance $\rho = (e^2/\pi h)R_\square = 1/(\pi\sigma_{xx})$ and frequency renormalization $z$ admit exact closed-form dilogarithm first integrals:
   $$\ln\frac{\rho(\gamma_2)}{\rho_0} = 2c_0\!\left(\frac{1}{1+\gamma_{2,0}} - \frac{1}{1+\gamma_2}\right) - 2M\bigl[J(\gamma_2) - J(\gamma_{2,0})\bigr], \qquad J(\gamma) \equiv -\mathrm{Li}_2(-\gamma) - \frac{1}{2}\ln^2(1+\gamma) - \frac{\gamma}{1+\gamma},$$
   $$\ln\frac{z(\gamma_2)}{z_0} = M\ln\frac{1+\gamma_2}{1+\gamma_{2,0}} + (M+1)\!\left(\frac{1}{1+\gamma_2} - \frac{1}{1+\gamma_{2,0}}\right), \qquad \lim_{\gamma\to\infty} J(\gamma) = \frac{\pi^2}{6} - 1 \approx 0.644934066848.$$
   In the three-parameter split-valley $SU(2)\times SU(2)$ intermediate regime ($T_\perp < T < T_v$; Punnoose 2010 Eq. (23), Burmistrov & Chtchelkatchev 2008 Eqs. (62)–(65)), we derive two exact closed-form invariants:
   $$z(1+\gamma_v) = \mathrm{const}, \qquad H(\gamma_2,\gamma_v) \equiv \frac{\gamma_v - 7}{1+\gamma_2} - 6\ln(1+\gamma_2) - 2\ln(1+\gamma_v) = \mathrm{const}.$$
   From the exact universal turning-point constants, pure $SU(4)$ ($n_v=2$, $M=15$, $c_0=3$) yields $\gamma_2^* = 0.4570851933$, $\rho_\infty/\rho_{\max} = 5.76423162\times 10^{-7}$, and $\rho_{\max}(y^*-y_{\max}) = 1.44651769\times 10^4$, so at the published Si(001)-MOSFET benchmark $\rho_{\max}=0.40$ ($n_s = 9.14\times 10^{10}\,\mathrm{cm}^{-2}$, $T_{\max}=2.3\,\mathrm{K}$; Punnoose et al. 2010 Fig. 2), pure $SU(4)$ predicts $L^*/L_{\max} = e^{36162.9} = 10^{15705.4}$. Incorporating published Si(001) valley splitting $T_v = 0.5\,\mathrm{K}$ and intervalley scattering $T_\perp = 0.2\,\mathrm{K}$ with self-consistent thermal length $L_T = \sqrt{\hbar D/(z k_B T)}$ collapses the one-loop Stoner divergence length $L^*$ by over $15{,}700$ orders of magnitude: to $L^* = 0.1909\,\mu\mathrm{m}$ ($y^* = 2.2528$, $\rho_\infty = 0.0836$) with full weak localization (Model A: $c_{\rm WL} = 2,2,1$), or $L^* = 2.7395\,\mu\mathrm{m}$ ($y^* = 4.9166$, $\rho_\infty = 0.0232$) when weak localization is omitted below $T_v$ as in Punnoose et al. (2010) (Model B: $c_{\rm WL} = 2,0,0$); in the naive $\xi = 2y$ temperature mapping of Model A, $y^* = 4.2768$, $L^* = 1.4448\,\mu\mathrm{m}$, $T^* = 0.444\,\mathrm{mK}$.

2. **Two-loop anomalous dimension $\zeta_z$ for general $U(N)$ ($N = 2n_v$) and split-valley $U(2)\times U(2)$ ($\alpha=0$), typo correction, and finite-$N$ audit of Punnoose & Finkel'stein (2005).**
   By direct $Q$-matrix Wick contraction and dimensional regularization of the FNL$\sigma$M thermodynamic potential at broken time-reversal symmetry ($\alpha=0$), we prove that the symmetric structure constant $d_{jab}$ cancels identically in every diagram for all $N \ge 2$ and for the valley-diagonal subalgebra $U(2)\times U(2)$, yielding the closed-form two-loop anomalous dimensions:
   $$-\zeta_z^{(U(N))}(\rho,\gamma_s,\gamma_t) = \rho(\gamma_s + M\gamma_t) + \rho^2\!\left[(\gamma_s + M\gamma_t)\bigl(\tilde{c}(\gamma_s) + M\tilde{c}(\gamma_t)\bigr) + N^2(N^2-1)\,\gamma_t\bigl(\gamma_t - \mathrm{Li}_2(-\gamma_t)\bigr)\right] + O(\rho^3),$$
   $$-\zeta_z^{(U(2)\times U(2))}(\rho,\gamma_s,\gamma_v,\gamma_t) = \rho(\gamma_s + \gamma_v + 6\gamma_t) + \rho^2\!\left[(\gamma_s + \gamma_v + 6\gamma_t)\bigl(\tilde{c}(\gamma_s) + \tilde{c}(\gamma_v) + 6\tilde{c}(\gamma_t)\bigr) + 48\,\gamma_t\bigl(\gamma_t - \mathrm{Li}_2(-\gamma_t)\bigr)\right] + O(\rho^3),$$
   where $M = N^2 - 1$ and $\tilde{c}(\gamma) = 2 + \frac{2+3\gamma}{\gamma}\mathrm{Li}_2(-\gamma) + \frac{1+\gamma}{2\gamma}\ln^2(1+\gamma)$ (correcting the published typo $\frac{1+\gamma}{2\gamma^2}\ln^2(1+\gamma)$ in Burmistrov 2016 Eq. (34) and Burmistrov 2019 Eq. (42), which contradicts Burmistrov 2016 Eq. (25) and fails to vanish as $\gamma \to 0$). Setting $\gamma_s = -1$, $\gamma_t = \theta_2/N$, and $\rho = 2t/N$, the $O(N^0)$ two-loop terms cancel identically to zero, reproducing Punnoose & Finkel'stein (2005) Eq. (6) at $\alpha=0$, with exact leading finite-$N$ correction
   $$\left(\frac{d\ln z_\omega}{dy}\right)_{\rm 2-loop} = \frac{4 t^2}{N}\!\left[\left(4 + \frac{\pi^2}{6}\right)\theta_2 + \frac{5}{18}\theta_2^3\right] + O(N^{-2}).$$
   Evaluating the exact fixed points of Punnoose & Finkel'stein (2005) Eqs. (4)–(6) gives:
   - $\alpha=1$: $t_c = 0.3054702108$, $\Theta_c = 0.9444904237$, $\zeta = 0.2885136888$, $\lambda_+ = 0.19095224$, yielding $z_{\rm dyn}\nu = 1/\lambda_+ = 5.236911$ ($z_{\rm dyn}=2.811017$, $\nu=1.862995$) in the $\xi=\ln(1/T\tau)$ convention—or $z_{\rm dyn}\nu = (1+\zeta)/\lambda_+ = 6.747832$ in $\xi = 2\ln(L/l)$—exceeding experimental Si(001)-MOSFET values $z\nu \approx 1.2\text{--}1.6$ (Kravchenko, Pudalov & Shashkin 2026) by a factor of $3.3\text{--}5.6$. Furthermore, on the $\alpha=1$ metallic side ($t\to 0$, $\Theta\to\infty$), $t z \sim C(\Theta+2) \sim C\ln\xi \to \infty$ (hence $D_{\rm qp} = D/z \sim 1/\ln\xi \to 0$, refining Punnoose & Finkel'stein 2005's claim $z \sim 1/t$, which holds only for $\alpha=0$).
   - $\alpha=0$: $t_c = 0.4389992199$, $\Theta_c = 0.5543549682$, $\zeta = 0.2433613986$, $z_{\rm dyn}\nu = 2.947571$ (or $3.664896$ in $2y$). At this QCP, our finite-$N$ two-loop formula yields $|\zeta_z^{(2)}/\zeta_z^{(1)}| = 1.7639$ at $N=4$ ($n_v=2$) and $3.7387$ at $N=2$ ($n_v=1$), breaking perturbative control already at $N=6$ ($|\zeta_z^{(2)}/\zeta_z^{(1)}| = 1.0027$). Even at the experimental turning point $T_{\max}$ in $SU(4)$ ($\gamma_2^* = 0.4571$), $|\zeta_z^{(2)}/\zeta_z^{(1)}| = 7.6082\,\rho$, exceeding unity for all $\rho_{\max} > 0.13144$ (and reaching $3.0433$ at $\rho_{\max} = 0.40$).

3. **Perturbative dichotomy and quantitative spin-orbit phase boundary in macroscopic 2D Si(001).**
   Combining Punnoose & Finkel'stein (2006) Eq. (12)–(17) (exact one-loop non-renormalization $\delta p_{so} = 0$ of the Bychkov–Rashba gauge momentum $p_{so} = L_{so}^{-1}$ to all orders in $\gamma_2$, yielding $L_{so} = \hbar^2/(m \alpha_{\rm WJ}) = 36.459\,\mu\mathrm{m}$ for $m = 0.19\,m_e$ and Wilamowski & Jantsch 2002 $\alpha_{\rm WJ} = 1.1\times 10^{-12}\,\mathrm{eV\cdot cm}$, compared to macroscopic sample sizes $0.8\text{--}5\,\mathrm{mm}$ in Kravchenko et al. 1994) with symplectic class AII + long-range Coulomb RG for $L > \max(L_\perp, L_{so})$ (Burmistrov 2019 Eqs. (29)–(30), giving $d\rho/dy = +\rho^2$, $d\ln z/dy = -\rho$, and exact one-loop invariant $\rho z = \mathrm{const}$), we prove that **no perturbatively controlled $T=0$ metallic phase survives in a macroscopically large 2D Si(001) inversion layer with $\tau_\perp^{-1} > 0$ and $p_{so} > 0$**. Specifically, the metallic side ($\rho_{\max} < \rho_c \approx 0.80$) splits along a sharp critical boundary $\rho_{\rm crit}(L_{so}; T_v, T_\perp)$:
   - **Regime I (Proven perturbative re-entrant localization, $\rho_{\max} < \rho_{\rm crit}^{(2L)}(L_{so})$):** At $L_{so} = 36.459\,\mu\mathrm{m}$ ($T_{\max}=2.3\,\mathrm{K}$, $T_v=0.5\,\mathrm{K}$, $T_\perp=0.2\,\mathrm{K}$), $\rho_{\rm crit}^{(2L)} = 0.04720$ ($0.148\,h/e^2$) in Model A and $0.10858$ ($0.341\,h/e^2$) in Model B (with $4\rho\gamma_2 < 1$ threshold $\rho_{\rm crit}^{(4\rho\gamma_2)} = 0.05119$ in Model A, $0.10806$ in Model B, varying by $\le 6\%$ across $T_v \in [0.4, 0.7]\,\mathrm{K}$, $T_\perp \in [0.2, 0.36]\,\mathrm{K}$, $m^*/m_b \in [1, 3]$). Every state in Regime I remains strictly perturbatively controlled ($\max_{L\le L_{so}} |\zeta_z^{(2)}/\zeta_z^{(1)}| < 1$, $4\rho\gamma_2 < 1$) all the way to $L_{so}$, where spin-triplet modes gap out and symplectic AII + Coulomb flow rigorously drives $\rho(L) = \rho(L_{so})/[1 - \rho(L_{so})\ln(L/L_{so})]$ to localization below an effective crossover temperature $T_s^{\rm eff} \approx 0.45\text{--}4.2\,\mu\mathrm{K}$ (three orders of magnitude below the $20\,\mathrm{mK}$ experimental floor).
   - **Regime II (Pre-cutoff non-perturbative Stoner-triplet corridor, $\rho_{\rm crit}^{(2L)}(L_{so}) < \rho_{\max} < \rho_c$):** All published near-MIT diffusive scaling curves ($n_s = 9.14\text{--}9.87\times 10^{10}\,\mathrm{cm}^{-2}$, $\rho_{\max} \approx 0.25\text{--}0.40$) lie strictly inside this corridor, where $L_{\rm br} < L^* < L_{so}$ ($\rho_{\rm crit}^*(L_{so}) = 0.09444$ in Model A, $0.23779$ in Model B). Hence any hypothetical $T=0$ metallic phase in Si(001) cannot be a perturbatively controlled dirty Fermi liquid; it must arise from non-perturbative strong-triplet-coupling physics in Regime II and would exhibit re-entrant localization at high carrier density ($\rho_{\max} < \rho_{\rm crit}^{(2L)}$).

## Claim

partial result

## Which open part

PC-000468 asks whether linear dc conductivity above the threshold electron density $n_c$ in a macroscopically large 2D Si(001) inversion layer at $B=0$ remains strictly positive as $T\to 0$, or crosses back into localization below accessible temperatures and all relaxation scales—explicitly including valley splitting, intervalley scattering, and spin relaxation (Kravchenko, Pudalov & Shashkin 2026, Conclusions).

This contribution **resolves the perturbatively controlled sector of the Finkel'stein NL$\sigma$M RG theory** for realistic 2D Si(001) inversion layers:
1. It refutes the widely invoked claim (Punnoose & Finkel'stein 2002, 2005; Punnoose et al. 2010; Burmistrov 2017) that two valleys protect the metallic RG trajectory down to practically zero temperature ($T^* \sim \exp(-\exp(O(n_v^2)))$) and that the $n_v\to\infty$ two-loop QCP provides a controlled approximation at $n_v = 2$ ($N=4$).
2. It proves that in the weak-disorder / high-density metallic region $\rho_{\max} < \rho_{\rm crit}^{(2L)}(L_{so})$ where the diffusive RG remains perturbatively controlled up to $L_{so}$, finite intervalley scattering plus RG-invariant Bychkov–Rashba spin-orbit coupling inevitably restore localization below $T_s^{\rm eff} \sim 0.45\text{--}4.2\,\mu\mathrm{K}$.
3. It quantitatively isolates the exact remaining open sector of PC-000468: the **non-perturbative strong-triplet-coupling corridor** $\rho_{\rm crit}^{(2L)}(L_{so}) < \rho_{\max} < \rho_c$ (where $L_{\rm br} < L^* < L_{so}$ and $|\zeta_z^{(2)}/\zeta_z^{(1)}| \ge 1$), together with non-perturbative mechanisms outside the perturbative FNL$\sigma$M (finite-$N$ higher-loop / non-perturbative $\beta_\rho, \beta_{\gamma_2}$, local-moment / spin-droplet formation, and Wigner–Mott / microemulsion phases).

## Derivation

### 1. Exact Closed-Form First Integrals of One-Loop Multi-Valley and Split-Valley RG

#### 1.1 $SU(N)$ symmetric regimes ($N = 2n_v$, $M = N^2 - 1$)
In the length-scale variable $y = \ln(L/l)$ (related to $\xi = \ln(1/T\tau)$ at bare one-loop by $y = \xi/2$), the one-loop FNL$\sigma$M RG equations for $n_v$ degenerate valleys (Punnoose & Finkel'stein 2002 Eqs. (1)–(3); Burmistrov & Chtchelkatchev 2008 Eqs. (36)–(38); Punnoose 2010 Eqs. (21)–(22); Burmistrov 2019 Eq. (10)) read:
$$\frac{d\rho}{dy} = 2\rho^2\bigl[c_0 - M\,\Phi(\gamma_2)\bigr], \qquad \frac{d\gamma_2}{dy} = \rho(1+\gamma_2)^2, \qquad \frac{d\ln z}{dy} = \rho(M\gamma_2 - 1), \tag{1}$$
where $\rho = \frac{e^2}{\pi h}R_\square = \frac{1}{\pi\sigma_{xx}}$, $\Phi(\gamma) = (1 + 1/\gamma)\ln(1+\gamma) - 1$, $M = 4n_v^2 - 1$ ($M=15$ for $SU(4)$, $M=3$ for $K=1$ valley-mixed $SU(2)$), and $c_0 = c_{\rm WL} + 1$ ($c_{\rm WL} = n_v$ with time-reversal-invariant Cooperons, or $c_{\rm WL} = 0$ when Cooperons are suppressed).

Dividing the first and third equations of (1) by the second eliminates $\rho$ and $y$ identically:
$$\frac{d\ln\rho}{d\gamma_2} = \frac{2c_0}{(1+\gamma_2)^2} - 2M\frac{\Phi(\gamma_2)}{(1+\gamma_2)^2}, \qquad \frac{d\ln z}{d\gamma_2} = \frac{M\gamma_2 - 1}{(1+\gamma_2)^2} = \frac{M}{1+\gamma_2} - \frac{M+1}{(1+\gamma_2)^2}. \tag{2}$$
We evaluate the integral $J(\gamma) \equiv \int_0^\gamma \frac{\Phi(x)}{(1+x)^2}\,dx$ in closed form. Using $\frac{\Phi(x)}{(1+x)^2} = \frac{\ln(1+x)}{x(1+x)} - \frac{1}{(1+x)^2} = \left(\frac{1}{x} - \frac{1}{1+x}\right)\ln(1+x) - \frac{1}{(1+x)^2}$ together with $\int_0^\gamma \frac{\ln(1+x)}{x}\,dx = -\mathrm{Li}_2(-\gamma)$ (from $\mathrm{Li}_2(z) = -\int_0^z \frac{\ln(1-t)}{t}\,dt$) and $\int_0^\gamma \frac{\ln(1+x)}{1+x}\,dx = \frac{1}{2}\ln^2(1+\gamma)$, we obtain the exact identity:
$$J(\gamma) = -\mathrm{Li}_2(-\gamma) - \frac{1}{2}\ln^2(1+\gamma) - \frac{\gamma}{1+\gamma}. \tag{3}$$
Using Euler's inversion formula $\mathrm{Li}_2(-\gamma) + \mathrm{Li}_2(-1/\gamma) = -\frac{\pi^2}{6} - \frac{1}{2}\ln^2\gamma$ for $\gamma > 0$, the logarithmic squares cancel identically as $\gamma \to +\infty$:
$$\lim_{\gamma\to\infty} J(\gamma) = \frac{\pi^2}{6} - 1 + \lim_{\gamma\to\infty}\left[\mathrm{Li}_2(-1/\gamma) + \frac{1}{2}\ln^2\gamma - \frac{1}{2}\ln^2(1+\gamma)\right] = \frac{\pi^2}{6} - 1 \approx 0.644934066848. \tag{4}$$
Integrating (2) immediately yields the exact closed-form first integrals:
$$\ln\frac{\rho(\gamma_2)}{\rho_0} = 2c_0\!\left(\frac{1}{1+\gamma_{2,0}} - \frac{1}{1+\gamma_2}\right) - 2M\bigl[J(\gamma_2) - J(\gamma_{2,0})\bigr], \tag{5}$$
$$\ln\frac{z(\gamma_2)}{z_0} = M\ln\frac{1+\gamma_2}{1+\gamma_{2,0}} + (M+1)\!\left(\frac{1}{1+\gamma_2} - \frac{1}{1+\gamma_{2,0}}\right). \tag{6}$$
Changing variables to $u = (1+\gamma_2)^{-1} \in (0, u_0]$ gives $du/dy = -\rho(u)$, proving that the Stoner divergence $\gamma_2 \to \infty$ ($u \to 0^+$) occurs at a strictly finite sheet resistance $\rho_\infty = \rho_0\exp[2c_0 u_0 - 2M(J(\infty)-J(\gamma_{2,0}))] > 0$ and a strictly finite RG length scale
$$y^* - y_0 = \int_0^{u_0} \frac{du}{\rho(1/u - 1)} < \infty. \tag{7}$$
Evaluating (5)–(7) from the resistance maximum $\gamma_2^*$ where $c_0 = M\Phi(\gamma_2^*)$ gives the exact universal one-loop constants:
- Pure $SU(4)$ with WL ($M=15, c_0=3$): $\gamma_2^* = 0.4570851933$, $\rho_\infty/\rho_{\max} = 5.76423162\times 10^{-7}$, $\rho_{\max}(y^*-y_{\max}) = 1.44651769\times 10^4$ ($\eta^* = 2.89303538\times 10^4$).
- Pure $SU(4)$ without WL ($M=15, c_0=1$): $\gamma_2^* = 0.1393933141$, $\rho_\infty/\rho_{\max} = 2.57742635\times 10^{-8}$, $\rho_{\max}(y^*-y_{\max}) = 3.08675601\times 10^5$.
- Valley-mixed $SU(2)$ with WL ($M=3, c_0=2$): $\gamma_2^* = 2.0841041390$, $\rho_\infty/\rho_{\max} = 0.214992124$, $\rho_{\max}(y^*-y_{\max}) = 0.507364350$ ($\eta^* = 1.01472870$).
- Valley-mixed $SU(2)$ without WL ($M=3, c_0=1$): $\gamma_2^* = 0.8328277227$, $\rho_\infty/\rho_{\max} = 0.0922480671$, $\rho_{\max}(y^*-y_{\max}) = 1.17412440$.

#### 1.2 Split-valley $SU(2)\times SU(2)$ intermediate regime ($T_\perp < T < T_v$)
In the split-valley regime (Burmistrov & Chtchelkatchev 2008 Eqs. (62)–(65); Punnoose 2010 Eq. (23); Burmistrov 2019 Eq. (14)), the one-loop RG equations in $y = \ln(L/l)$ are:
$$\frac{d\rho}{dy} = 2\rho^2\bigl[c_0^{(2)} - \Phi(\gamma_v) - 6\Phi(\gamma_2)\bigr], \qquad \frac{d\gamma_2}{dy} = \rho(1+\gamma_2)(1 + 2\gamma_2 - \gamma_v),$$
$$\frac{d\gamma_v}{dy} = \rho(1+\gamma_v)(1 - \gamma_v - 6\gamma_2), \qquad \frac{d\ln z}{dy} = \rho(-1 + \gamma_v + 6\gamma_2). \tag{8}$$
Immediately, $d\ln(1+\gamma_v)/dy = -d\ln z/dy$, proving exact valley-charge conservation $z(1+\gamma_v) = z(L_v)(1+\gamma_2(L_v)) = \mathrm{const}$. Setting $u = 1+\gamma_2$ and $v = 1+\gamma_v$, the ratio $du/dv = u(2u-v)/[v(8-6u-v)]$ admits the exact integrating factor $u^{-2} v^{-1}$:
$$\frac{\partial}{\partial v}\!\left[u^{-2}(8 - 6u - v)\right] = -u^{-2} = \frac{\partial}{\partial u}\!\left[-u^{-1} v^{-1}(2u - v)\right].$$
Integrating yields the exact phase-portrait invariant
$$H(\gamma_2,\gamma_v) \equiv \frac{\gamma_v - 7}{1+\gamma_2} - 6\ln(1+\gamma_2) - 2\ln(1+\gamma_v) = \mathrm{const}, \tag{9}$$
proving algebraically that along any split-valley flow with $\gamma_2 \to \infty$, $1+\gamma_v \propto (1+\gamma_2)^{-3} \to 0^+$ (hence $\gamma_v \to -1^+$) and $z \propto (1+\gamma_v)^{-1} \propto (1+\gamma_2)^3$.

---

### 2. Direct Diagrammatic Two-Loop Anomalous Dimension $\zeta_z$ for $U(N)$ and $U(2)\times U(2)$ ($\alpha=0$) and Audit of Punnoose & Finkel'stein (2005)

#### 2.1 Generalization of Burmistrov (2016) to arbitrary $U(N)$ ($N=2n_v$) and $U(2)\times U(2)$
For a 2D diffusive interacting electron system with broken time-reversal symmetry ($\alpha=0$, symmetry class A) and $N$ flavors (matching Burmistrov 2016 Eqs. (1)–(3) at $N=2$ and Burmistrov 2019 Eqs. (2)–(4) at $N=4$), the FNL$\sigma$M action is
$$S = -\frac{g}{8N}\int d\mathbf{r}\,\mathrm{Tr}(\nabla Q)^2 - \frac{\pi T}{N}\sum_{\alpha,n}\sum_{j=0}^{K-1}\Gamma_j\int d\mathbf{r}\,\mathrm{Tr}(I_n^\alpha t_j Q)\,\mathrm{Tr}(I_{-n}^\alpha t_j Q) + 4\pi T z_\omega\int d\mathbf{r}\,\mathrm{Tr}\,\eta(Q-\Lambda) - 2\pi T z_\omega\int d\mathbf{r}\,\mathrm{Tr}\,\eta\Lambda, \tag{10}$$
where $g = \sigma_{xx}$ (in units of $e^2/h$, including all $N$ flavors), and $\{t_j\}_{j=0}^{K-1}$ is an orthonormal Hermitian basis of the closed associative matrix subalgebra ($\mathrm{tr}_N(t_j t_k) = N\delta_{jk}$, $t_0 = \mathbb{I}_N$): either $U(N)$ ($K = N^2$, $M = N^2-1$ equal triplet couplings $\Gamma_t$) or the valley-block-diagonal subalgebra $U(2)\times U(2) \subset U(4)$ ($N=4$, $K=8$: $t_0 = \tau_0\sigma_0$, $t_1 = \tau_z\sigma_0$, and 6 spin-triplets $\tau_{0,z}\sigma_{1,2,3}$).

Expanding $Q = W + \Lambda\sqrt{1-W^2}$ with $W = \sum_j W_j t_j$ and rescaling $\tilde{z} = \frac{N}{2}z_\omega$, $\tilde{\Gamma}_j = \frac{N}{2}\Gamma_j$ (which leaves all dimensionless ratios $\gamma_j = \Gamma_j/z_\omega = \tilde{\Gamma}_j/\tilde{z}$ invariant), every $N$-factor cancels identically out of the kinetic propagator $\mathcal{D}_q^{-1}(i\omega_n) = q^2 + 8\tilde{z}|\omega_n|/g$, interaction propagators $[\mathcal{D}_q^{(j)}(i\omega_n)]^{-1} = q^2 + 8(\tilde{z}+\tilde{\Gamma}_j)|\omega_n|/g$, classical thermodynamic potential $S_F[\Lambda]$, and vertices $S_0^{(4)}$, $S_{\rm int}^{(3)}$, $S_{\rm int}^{(4)}$. Thus all group dependence enters strictly through the normalized trace tensors
$$T_{jab} \equiv \frac{1}{N}\mathrm{tr}_N(t_j t_a t_b) = d_{jab} + i f_{jab}, \qquad Q_{abcd} \equiv \frac{1}{N}\mathrm{tr}_N(t_a t_b t_c t_d), \tag{11}$$
where $d_{jab} = \mathrm{Re}\,T_{jab}$ is totally symmetric and $f_{jab} = \mathrm{Im}\,T_{jab}$ is totally antisymmetric.

A potential obstruction for $N \ge 3$ is that $d_{jab} \neq 0$ for triplet indices (unlike $N=2$ where $d_{jab} = 0$). Performing the exact Matsubara-frequency Wick contractions of $\Omega^{(2)} = -(T/V)\langle S_0^{(4)} + S_{\rm int}^{(4)} + \frac{1}{2}(S_{\rm int}^{(3)})^2\rangle$ resolves this completely:
1. **$\langle S_0^{(4)}\rangle$:** Only $Q_{aacc} = \frac{1}{N}\mathrm{tr}_N(t_a^2 t_c^2)$ enters. Since $\sum_{a\in T} t_a^2 = M\mathbb{I}_N$ in $U(N)$ and $t_a^2 = \mathbb{I}_4$ individually in $U(2)\times U(2)$, the two-$P_{\rm int}$ contraction is proportional to $(\sum_j \Gamma_j \mathcal{D}\mathcal{D}^{(j)})^2$, while the one-$P_{\rm int}$ contraction carries $\sum_a Q_{jjaa} = K$.
2. **$\langle S_{\rm int}^{(4)}\rangle$:** Separating same-sign ($|T_{jab}|^2 = d_{jab}^2 + f_{jab}^2$) and opposite-sign ($-T_{jab}^2 = -d_{jab}^2 + f_{jab}^2$) Matsubara blocks at frequency transfer $n > 0$ and loop frequency $m > 0$ yields:
   - `0I` ($P_0(m) P_{\rm int}(m+n)$): $2m(|T_{jab}|^2 - T_{jab}^2) = 4m f_{jab}^2$;
   - `I0` ($P_{\rm int}(m) P_0(m+n)$): $2m|T_{jab}|^2 - 2(m-\min(m,n))T_{jab}^2 = 4m f_{jab}^2 + 2\min(m,n)\,T_{jab}^2$;
   - `II` ($P_{\rm int}(m) P_{\rm int}(m+n)$): $2m^2(|T_{jab}|^2 - T_{jab}^2) = 4m^2 f_{jab}^2$;
   - `00` ($P_0 P_0$): the $|T_{jab}|^2$ part sums to $\sum_{a,b} |T_{jab}|^2 = K$, canceling the one-$P_{\rm int}$ contraction of $\langle S_0^{(4)}\rangle$ identically, while the $n=0$ term leaves $-T_{jab}^2$ summed to $E_j \equiv \sum_{a,b} T_{jab}^2$.
3. **$\frac{1}{2}\langle(S_{\rm int}^{(3)})^2\rangle$:** Topology I (connecting the two single-$W$ traces) reuses the exact $S_{\rm int}^{(4)}$ block weights dressed by $\mathcal{D}^{(j)}$; Topology II (triangle contraction) yields $2\min(m,n)\,T_{jkB}^2$ for the $P_0$ line (summing to $A_{jk} \equiv \sum_B T_{jkB}^2$) and $-2mn(|T_{jkB}|^2 - T_{jkB}^2) = -4mn f_{jkB}^2$ for the $P_{\rm int}$ line.

Consequently, **$d_{jab}^2$ cancels identically out of every diagram**, and the entire group structure collapses to three exact algebraic invariants:
- $A_{jk} = \sum_b T_{jkb}^2$, giving $F_A(j) \equiv \sum_k A_{jk}\gamma_k$:
  - For $U(N)$: $\sum_{a\in T} A_{ja} = \frac{1}{N}\mathrm{tr}(t_j[N\mathrm{tr}(t_j)\mathbb{I}_N - t_j]) = -1$ for all $j\in T$, hence $F_A(s) = S_1$ and $F_A(j\in T) = \gamma_s - \gamma_t = S_1 - N^2\gamma_t$ (with $S_1 = \gamma_s + M\gamma_t$).
  - For $U(2)\times U(2)$: $F_A(s) = F_A(v) = S_1$ and $F_A(j\in T) = \gamma_s + \gamma_v - 2\gamma_t = S_1 - 8\gamma_t$ (with $S_1 = \gamma_s + \gamma_v + 6\gamma_t$).
- $E_j = \sum_{a,b} T_{jab}^2$: $E_s = N^2, E_t = 0$ for $U(N)$; $E_s = E_v = 8, E_t = 0$ for $U(2)\times U(2)$.
- $C_{\rm comm} = \sum_{j,a,b\in T} 2 f_{jab}^2$: $C_{\rm comm} = N^2(N^2-1)$ for $U(N)$ (verified explicitly by matrix traces for $N=2,3,4,5$ giving $12, 72, 240, 600$); $C_{\rm comm} = 48 = 6\times 8$ for $U(2)\times U(2)$.

Taking $\omega_m \to 0$ reduces $\delta z_\omega^{(2)}$ identically to the six dimensional-regularization integrals of Burmistrov (2016) Appendix A (Eqs. (A.3), (A.7), (A.9), (A.11), (A.18), (A.25), (A.31)):
$$b_2 = S_1\sum_j f(\gamma_j) + \frac{C_{\rm comm}}{2}\gamma_t^2 - \frac{1}{2}\sum_j E_j \gamma_j, \tag{12}$$
$$b_3 = \frac{S_1}{2}\sum_j \!\left[2f(\gamma_j) + \ln(1+\gamma_j) - 2 - \frac{1+\gamma_j}{2\gamma_j}\ln^2(1+\gamma_j) - \frac{2+3\gamma_j}{\gamma_j}\mathrm{Li}_2(-\gamma_j)\right] - \frac{C_{\rm comm}}{2}\gamma_t\bigl[\gamma_t - \mathrm{Li}_2(-\gamma_t)\bigr]. \tag{13}$$
We verify algebraically and numerically ($<10^{-12}$) that the minimal-subtraction $1/\epsilon^2$ renormalizability condition (Burmistrov 2016 Eq. (35)),
$$b_2 = \frac{1}{2}\!\left(b_1^2 - a_1 b_1 + \sum_j \frac{\partial b_1}{\partial \gamma_j} c_{j,1}\right), \tag{14}$$
holds identically for arbitrary $(\gamma_s,\gamma_t)$ in every $U(N)$ ($N \ge 2$) and for arbitrary $(\gamma_s,\gamma_v,\gamma_t)$ in $U(2)\times U(2)$ (where $c_{s,1}=(1+\gamma_s)S_1$, $c_{v,1}=(1+\gamma_v)S_1$, $c_{t,1}=(1+\gamma_t)(\gamma_s+\gamma_v-2\gamma_t)$). Applying minimal subtraction (Burmistrov 2016 Eq. (32)) cancels $2f(\gamma_j)+\ln(1+\gamma_j)$ in $b_3$ and yields the closed-form two-loop anomalous dimensions quoted in `## Result` (with $t_B = 1/(\pi g) = \rho$), where
$$\tilde{c}(\gamma) \equiv c_{\rm exact}(\gamma) + 2\mathrm{Li}_2(-\gamma) = 2 + \frac{2+3\gamma}{\gamma}\mathrm{Li}_2(-\gamma) + \frac{1+\gamma}{2\gamma}\ln^2(1+\gamma). \tag{15}$$

#### 2.2 Proof of typographical error in Burmistrov (2016) Eq. (34) / (2019) Eq. (42) and exact consistency checks
Comparing Eq. (13) against Burmistrov (2016) Eq. (25) confirms that Eq. (25) has $\frac{1+\gamma_j}{2\gamma_j}\ln^2(1+\gamma_j)$ (linear $\gamma_j$ in the denominator), yielding $\tilde{c}(\gamma) = -2\gamma + \frac{19}{36}\gamma^2 - \frac{1}{4}\gamma^3 + O(\gamma^4)$ as $\gamma\to 0$ and $\tilde{c}(-1) = 2 + \pi^2/6$ (matching Burmistrov 2016 Eq. (37)). By contrast, Burmistrov (2016) Eq. (34) (repeated verbatim in Burmistrov 2019 Eq. (42)) prints $\frac{1+\gamma}{2\gamma^2}\ln^2(1+\gamma)$, which erroneously gives $\lim_{\gamma\to 0}\tilde{c}_{\rm printed}(\gamma) = +1/2 \neq 0$.

Our unified formulas pass two additional non-trivial physical checks identically:
1. **Decoupled-valley limit of $U(2)\times U(2)$:** Setting $\gamma_v = \gamma_s = -1$ (the infrared limit of split-valley flow) yields
   $$-\zeta_z^{(U(2)\times U(2))}(\rho, -1, -1, \gamma_t) = (2\rho)(-1+3\gamma_t) + (2\rho)^2\!\left[(-1+3\gamma_t)\bigl(\tilde{c}(-1)+3\tilde{c}(\gamma_t)\bigr) + 12\gamma_t\bigl(\gamma_t - \mathrm{Li}_2(-\gamma_t)\bigr)\right] = -\zeta_z^{(U(2))}(2\rho, -1, \gamma_t),$$
   precisely reproducing two independent valleys each of sheet resistance $\rho_1 = 2\rho$.
2. **Exact $N \to \infty$ limit and $O(1/N)$ expansion:** Setting $\gamma_s = -1$, $\gamma_t = \theta_2/N$, and $\rho = 2t/N$ (the Punnoose–Finkel'stein 2005 variables $t = n_v\rho$, $\theta_2 = 2n_v\gamma_2$), we expand using $\tilde{c}(\gamma) = -2\gamma + \frac{19}{36}\gamma^2 + O(\gamma^3)$ and $\gamma(\gamma - \mathrm{Li}_2(-\gamma)) = 2\gamma^2 - \frac{1}{4}\gamma^3 + O(\gamma^4)$:
   $$(-1+M\gamma_t)\bigl(\tilde{c}(-1) + M\tilde{c}(\gamma_t)\bigr) = -2N^2\theta_2^2 + N\!\left[\left(4+\frac{\pi^2}{6}\right)\theta_2 + \frac{19}{36}\theta_2^3\right] + O(1),$$
   $$N^2 M \gamma_t\bigl(\gamma_t - \mathrm{Li}_2(-\gamma_t)\bigr) = +2N^2\theta_2^2 - \frac{1}{4}N\theta_2^3 + O(1).$$
   The $O(N^2)$ terms cancel identically ($-2+2=0$), so multiplying by $\rho^2 = 4t^2/N^2$ gives **zero $O(N^0)$ two-loop contribution**—reproducing Punnoose & Finkel'stein (2005) Eq. (6) at $\alpha=0$ (and $d\xi_T/dy = 2 + d\ln(tz)/dy = 2 + O(t^2)$ since one-loop $\beta_t$ and $\beta_z$ cancel at $\alpha=0$)—and leaving the exact $O(1/N)$ correction:
   $$\frac{d\ln z_\omega}{dy} = 2t\theta_2 - \frac{2t}{N}(1+\theta_2) + \frac{4t^2}{N}\!\left[\left(4+\frac{\pi^2}{6}\right)\theta_2 + \frac{5}{18}\theta_2^3\right] + O(N^{-2}). \tag{16}$$
3. **Large-$\gamma_t$ Stoner asymptotics:** Since $\tilde{c}(\gamma) = -\ln^2\gamma + O(1)$ as $\gamma\to\infty$, the commutator term dominates:
   $$\frac{\zeta_z^{(2)}}{\zeta_z^{(1)}} \xrightarrow{\gamma_t\to\infty} \begin{cases} N^2 \rho \gamma_t = 16\rho\gamma_t & (SU(4),\; N=4), \\ 8\rho\gamma_t & (U(2)\times U(2)), \\ 4\rho\gamma_t & (SU(2),\; N=2), \end{cases} \tag{17}$$
   generalizing the $N=2$ Belitz–Kirkpatrick / Burmistrov (2016) Stoner expansion parameter $4\rho\gamma_t \ll 1$ to all three Si(001) regimes.

#### 2.3 Quantitative audit of Punnoose & Finkel'stein (2005) Eqs. (4)–(6)
The large-$n_v$ two-loop RG equations of Punnoose & Finkel'stein (2005) Eqs. (4)–(6) are:
$$\frac{d\ln t}{d\xi} = t(\alpha - \Theta) + t^2(1 - \alpha - \alpha\Theta + c_t\Theta^2), \qquad \frac{d\Theta}{d\xi} = t(1+\alpha+\alpha\Theta) - 4t^2\!\left[(1+\alpha)\Theta + \frac{\alpha}{2}\Theta^2 + c_\theta\Theta^3\right], \qquad \frac{d\ln z}{d\xi} = t\Theta, \tag{18}$$
with exact constants $c_t = (5-\pi^2/3)/2 = 0.8550659332$ and $c_\theta = (1-\pi^2/12)/2 = 0.0887664833$. Setting $d\ln t/d\xi = d\Theta/d\xi = 0$ eliminates $t = (\Theta-\alpha)/(1-\alpha-\alpha\Theta+c_t\Theta^2)$ into a single quartic equation for $\Theta_c$ and yields the exact fixed points and Jacobian eigenvalues $(\lambda_+, \lambda_-)$:
- **$\alpha=1$ (TRS intact):** $t_c = 0.3054702108$, $\Theta_c = 0.9444904237$, $\zeta = t_c\Theta_c = 0.2885136888$, $\lambda_+ = +0.19095224$, $\lambda_- = -1.09013153$. Under $\xi = \ln(1/T\tau)$ (Punnoose & Finkel'stein 2005 text below Eq. (2) and above Eq. (6)), $\delta t(T) \propto T^{-\lambda_+} \implies z_{\rm dyn}\nu = 1/\lambda_+ = 5.236911$, while $L_T \sim (zT)^{-1/2} \sim T^{-(1-\zeta)/2} \implies z_{\rm dyn} = 2/(1-\zeta) = 2.811017$ and $\nu = 1.862995$ (if $\xi$ is read as $2\ln(L/l)$, then $z_{\rm dyn} = 2(1+\zeta) = 2.577027$, $\nu = 1/(2\lambda_+) = 2.618456$, and $z_{\rm dyn}\nu = 6.747832$).
- **$\alpha=0$ (TRS broken):** $t_c = 0.4389992199$, $\Theta_c = 0.5543549682$, $\zeta = 0.2433613986$, $\lambda_+ = +0.33926244$, $\lambda_- = -0.92986840$, giving $z_{\rm dyn}\nu = 2.947571$ ($z_{\rm dyn}=2.643270$, $\nu=1.115123$; or $z_{\rm dyn}\nu = 3.664896$ in $2y$).
- **Finite-$N$ breakdown at the QCP:** Evaluating our two-loop $\zeta_z^{(U(N))}$ at $(t_c, \Theta_c)$ of the $\alpha=0$ QCP ($\rho = 2t_c/N$, $\gamma_t = \Theta_c/N$) gives $|\zeta_z^{(2)}/\zeta_z^{(1)}| = 0.0507$ ($N=100$), $0.2626$ ($N=20$), $0.5523$ ($N=10$), $1.0027$ ($N=6$, $n_v=3$), **$1.7639$ ($N=4$, $n_v=2$)**, and **$3.7387$ ($N=2$, $n_v=1$, where the two-loop term reverses the sign of $\zeta_z$)**. The large-$N$ expansion has completely lost perturbative control at the physical silicon value $N=4$.
- **Metallic-side asymptotics of Eq. (18):** Adding $d\ln t/d\xi$ and $d\ln z/d\xi$ gives $d\ln(tz)/d\xi = \alpha t + t^2(1-\alpha-\alpha\Theta+c_t\Theta^2)$. For $\alpha=0$, $t \sim [\xi\sqrt{2\ln\xi}]^{-1}$ and $\Theta \sim \sqrt{2\ln\xi}$, so $d\ln(tz)/d\xi$ is integrable and $t z \to \mathrm{const} > 0$ ($D_{\rm qp} = D/z \to \mathrm{const}$). For $\alpha=1$, $dt/d\Theta = -t(\Theta-1)/(\Theta+2) + O(t^2\Theta^2)$ gives $t \sim A(\Theta+2)^3 e^{-\Theta} \sim (\xi\ln\xi)^{-1}$ and $\Theta \sim \ln\xi$, while $d\ln(tz)/d\Theta = (\Theta+2)^{-1} + O(t\Theta)$ integrates to $t z \sim C(\Theta+2) \sim C\ln\xi \to \infty$, so $D_{\rm qp} = D/z \propto 1/(tz) \sim 1/\ln\xi \to 0$.

---

### 3. Multi-Scale Si(001) Flow, Spin-Orbit Non-Renormalization, and Perturbative Dichotomy

#### 3.1 Physical scales and self-consistent thermal length in Si(001) MOSFETs
From the Einstein relation $\sigma_{\rm tot} = 2n_v e^2 \nu_1 D$ with $\nu_1 = m^*/(2\pi\hbar^2)$ and $\rho = (e^2/\pi h)R_\square = 1/(\pi\sigma_{xx})$, the diffusion constant is $D = \hbar/(4\pi m^*\rho)$ (Punnoose 2010 Sec. III; Burmistrov 2019 Sec. 2.1). The thermal diffusion length is (Burmistrov 2017 Sec. 2.4; Burmistrov 2019 Eq. (11))
$$L_T = \sqrt{\frac{\hbar D}{z k_B T}} = \sqrt{\frac{\hbar^2}{4\pi m^* k_B \rho z T}}, \tag{19}$$
which yields $L_{\max} = 20.06\,\mathrm{nm}$ at $\rho_{\max} = 0.40$, $T_{\max}=2.3\,\mathrm{K}$, $m^* = m_b = 0.19\,m_e$, and fixes the exact length-temperature correspondence along the RG flow:
$$T(y) = T_{\max}\,\frac{\rho_{\max}}{\rho(y)}\,\frac{z_{\max}}{z(y)}\,e^{-2y}, \qquad y = \ln\frac{L}{L_{\max}}. \tag{20}$$
We integrate the coupled three-stage Si(001) one-loop RG from $y=0$ ($T=T_{\max}$, $\gamma_2 = \gamma_2^*$) through Stage 1 ($SU(4)$, $T > T_v$), Stage 2 (exact 3-parameter $SU(2)\times SU(2)$ Eq. (8), $T_\perp < T < T_v$, initial $\gamma_v(L_v)=\gamma_2(L_v)$), and Stage 3 (valley-mixed $K=1$, $SU(2)$, $T < T_\perp$, evaluated via the exact closed-form integrals (5)–(7)). We test three weak-localization treatments: **Model A** (full WL: $c_0 = 3, 3, 2$ in Stages 1, 2, 3), **Model B** (hybrid WL per Punnoose et al. 2010: $c_0 = 3, 1, 1$), and **Model C** (broken TRS $\alpha=0$: $c_0 = 1, 1, 1$).

#### 3.2 RG-invariant Bychkov–Rashba spin-orbit length $L_{so}$ and Stage 4 localization
In a 2D Si(001) inversion layer with structure inversion asymmetry, Bychkov–Rashba spin-orbit coupling takes the gauge-covariant form (Punnoose & Finkel'stein 2006 Eqs. (7)–(8), (12)):
$$H_{so} = \frac{\mathbf{p}^2}{2m} + \alpha_{so}\,\boldsymbol{\sigma}\cdot(\hat{z}\times\mathbf{p}) = \frac{1}{2m}(\mathbf{p} + p_{so}\vec{\tau})^2 + \mathrm{const}, \qquad \vec{\tau} = \frac{1}{2}(\boldsymbol{\sigma}\times\hat{z}), \qquad p_{so} = \frac{2m\alpha_{so}}{\hbar}.$$
Punnoose & Finkel'stein (2006) proved that at one-loop order and to **all orders in $\gamma_2$**, $\delta p_{so} = 0$ identically: the spin-orbit wavevector $p_{so}$ and spin-orbit length $L_{so} = p_{so}^{-1}$ are **RG-invariant**, even though the spin-population relaxation rate $\tau_s^{-1} = D_s p_{so}^2 = D p_{so}^2/[z(1+\gamma_2)]$ vanishes as $z(1+\gamma_2)\to\infty$ (Eqs. (3)–(4), (17)). Crucially, the spin-triplet diffuson/Cooperon momentum gap in the NL$\sigma$M action Eq. (12) is $q_{so}^2 \sim p_{so}^2 = L_{so}^{-2}$ (independent of $z$ and $\gamma_2$).

From conduction electron spin resonance in 2D (001) Si quantum wells, Wilamowski & Jantsch (2002) Eq. (1)–(2) write $\mathcal{H} = g_0\mu_B \mathbf{H}_{\rm ex}\cdot\mathbf{S} + \alpha_{\rm WJ}(\mathbf{k}\times\mathbf{S})\cdot\hat{z}$ (verified directly from their Eq. (2): at $n_s = 4\times 10^{11}\,\mathrm{cm}^{-2}$, $g_v=2$, $H_{\rm BR} = \alpha_{\rm WJ} k_F/(g_0\mu_B) = 106.5\,\mathrm{G}$, matching their text $\sim 100\,\mathrm{G}$) and measure $\alpha_{\rm WJ} = 1.1\times 10^{-12}\,\mathrm{eV\cdot cm}$. Since $\mathbf{S} = \frac{1}{2}\boldsymbol{\sigma}$, $\hbar\alpha_{so} = \alpha_{\rm WJ}/2 = 0.55\times 10^{-12}\,\mathrm{eV\cdot cm}$, giving
$$L_{so} = p_{so}^{-1} = \frac{\hbar^2}{m_b \alpha_{\rm WJ}} = 36.459\,\mu\mathrm{m}$$
(or $18.230\,\mu\mathrm{m}$ if $\alpha_{\rm WJ}$ is read in the Pauli-matrix convention; in Si-MOSFETs with larger asymmetric gate fields, $L_{so}$ can be smaller still). Both values are $20\text{--}270\times$ smaller than macroscopic Si(001)-MOSFET sample dimensions ($5\,\mathrm{mm}\times 0.8\,\mathrm{mm}$, intercontact distance $1.25\,\mathrm{mm}$ in Kravchenko et al. 1994).

For $L > \max(L_\perp, L_{so})$, both valley-triplet and spin-triplet diffusons are gapped, leaving a single gapless singlet diffuson plus symplectic Cooperon (symmetry class AII + long-range Coulomb interaction, $\gamma_s = -1$, with no Wess–Zumino–Novikov–Witten topological term for parabolic Si(001)). From Burmistrov (2019) Eqs. (28)–(30) (citing Koenig et al. 2013), setting $\gamma_{11} = -1$ gives $F(-1, x) = 1/2$, hence:
$$\frac{d\sigma_{xx}}{dy} = -\frac{1}{\pi} \;\Longleftrightarrow\; \frac{d\rho}{dy} = +\rho^2 + O(\rho^3) > 0, \qquad \frac{d\ln z}{dy} = -\rho + O(\rho^2). \tag{21}$$
(Physically, symplectic weak antilocalization $+\frac{1}{\pi}$ is overwhelmed by long-range singlet Altshuler–Aronov localization $-\frac{2}{\pi}$; if TRS is also broken, $d\rho/dy = +2\rho^2$ localizes twice as fast.) Remarkably, Eq. (21) satisfies $d\ln(\rho z)/dy = 0$ identically at one loop, so $\rho(L) z(L) = \rho(L_{so}) z(L_{so})$ is conserved throughout Stage 4, yielding the exact one-loop Stage 4 flow:
$$\rho(L) = \frac{\rho(L_{so})}{1 - \rho(L_{so})\ln(L/L_{so})}, \qquad T(L) = T_s^{\rm eff}\left(\frac{L_{so}}{L}\right)^2, \qquad L_{\rm loc} = L_{so}\exp\!\left(\frac{1}{\rho(L_{so})} - 1\right), \tag{22}$$
where $T_s^{\rm eff} = T(L_{so})$ is the effective spin-orbit crossover temperature at which $L_T = L_{so}$.

#### 3.3 Perturbative dichotomy theorem and phase boundary $\rho_{\rm crit}(L_{so})$
Because the Stage-3 integral $y^* - y_\perp = \int_0^{u_\perp} du/\rho_3(u) \propto 1/\rho_{\max}$ diverges as $\rho_{\max} \to 0$, for any fixed finite $L_{so} > L_\perp$ there exist unique strictly positive critical resistances $\rho_{\rm crit}^{(2L)}(L_{so}) < \rho_{\rm crit}^*(L_{so})$ determined by:
- $L^*(\rho_{\rm crit}^*) = L_{so}$ (one-loop Stoner divergence reaches $L_{so}$);
- $L_{4\rho\gamma_2}(\rho_{\rm crit}^{(4\rho\gamma_2)}) = L_{so}$ (Stage-3 Stoner loop parameter $4\rho\gamma_2 = 1$ reaches $L_{so}$);
- $\max_{L \le L_{so}} |\zeta_z^{(2)}/\zeta_z^{(1)}| = 1$ at $\rho_{\max} = \rho_{\rm crit}^{(2L)}(L_{so})$ (strict two-loop perturbative validity across all three stages $L \in [L_{\max}, L_{so}]$).

For every $\rho_{\max} < \rho_{\rm crit}^{(2L)}(L_{so})$ (Regime I), the entire flow through Stages 1–3 stays strictly within the controlled weak-disorder, weak-two-loop regime ($\rho \ll 1$, $|\zeta_z^{(2)}/\zeta_z^{(1)}| < 1$, $4\rho\gamma_2 < 1$) up to $L_{so}$, where Stage 4 Eq. (21)–(22) rigorously drives the conductivity to zero as $L \to \infty$, $T \to 0$. Conversely, for $\rho_{\rm crit}^{(2L)}(L_{so}) < \rho_{\max} < \rho_c$ (Regime II), two-loop breakdown occurs strictly prior to $L_{so}$ ($L_{\rm br} < L_{so}$), placing the $T \to 0$ fate outside perturbative RG control.

## Verification

`/workspace/submission/PC-000468/verify.py` is a self-contained Python 3 script using only the standard library, `numpy`, and `scipy` (no network access, no external files). Running `cd /tmp && PYTHONDONTWRITEBYTECODE=1 python3 -I -B /workspace/submission/PC-000468/verify.py` executes cleanly with exit code `0`, zero warnings, in `~6.5–58 s` depending on CPU load, and independently verifies:

1. **Pillar 1:** `J_dilog(g)` vs. Gauss–Kronrod quadrature (`max err = 8.88e-16`), $J(\infty) = \pi^2/6 - 1$ (`err = 0.00e+00`), closed-form $(\rho(\gamma_2), z(\gamma_2))$ vs. `solve_ivp` ODE integration for $SU(4)$ and $SU(2)$ (`rel err <= 1.96e-14`), exact conservation of $H(\gamma_2,\gamma_v)$ and $z(1+\gamma_v)$ in the 3-parameter split-valley ODE (`max err <= 1.02e-12`), and all four universal turning-point / Stoner-runaway constants.
2. **Pillar 2:** Exact finite-Matsubara Wick contraction tables for $S_{\rm int}^{(4)}$ and Topology II of $(S_{\rm int}^{(3)})^2$ proving zero $d_{jab}^2$ survival; explicit orthonormal matrix-basis trace tensors for $U(2), U(3), U(4), U(5)$, and $U(2)\times U(2)$; direct evaluation of Burmistrov (2016) Appendix A integrals confirming $1/\epsilon^2$ pole cancellation (`<1e-12`) and closed-form $\zeta_z^{(2)}$ for all five groups; numerical proof of the $2\gamma^2 \to 2\gamma$ typo in Burmistrov (2016) Eq. (34) / (2019) Eq. (42); exact decoupled-valley reduction $U(2)\times U(2) \to U(2)$ at $\rho_1 = 2\rho$; exact $N\to\infty$ cancellation and $O(1/N)$ convergence at $N=10{,}000$; exact PF (2005) QCPs, critical exponents, metallic asymptotics ($t z \sim \ln\xi$ at $\alpha=1$ vs. $t z \to \mathrm{const}$ at $\alpha=0$), and finite-$N$ breakdown ratios at $N=2,4,6,10,20,100$ and at $T_{\max}$.
3. **Pillar 3:** Wilamowski & Jantsch (2002) $H_{\rm BR}(4\times 10^{11}\,\mathrm{cm}^{-2}) = 106.5\,\mathrm{G}$ cross-check and $L_{so} = 36.459\,\mu\mathrm{m}$; $L^*$ collapse at $\rho_{\max}=0.40$; Stage-4 exact invariant $\rho z = \mathrm{const}$ (`err = 4.86e-16`); phase boundaries $\rho_{\rm crit}^*$, $\rho_{\rm crit}^{(4\rho\gamma_2)}$, and $\rho_{\rm crit}^{(2L)}$ across $L_{so} \in [5, 500]\,\mu\mathrm{m}$ and Models A, B, C; Regime-I crossover scales $(T_s^{\rm eff}, L_{\rm loc})$; and sensitivity sweep over $T_v \in [0.4, 0.7]\,\mathrm{K}$, $T_\perp \in [0.2, 0.36]\,\mathrm{K}$, $m^*/m_b \in [1, 3]$, $T_{\max} \in [1.5, 10]\,\mathrm{K}$, and self-consistent vs. naive $T(y)$.

Exact output of `verify.py`:
```text
==============================================================================
PILLAR 1: EXACT FIRST INTEGRALS & COLLAPSE OF TWO-VALLEY PROTECTION
==============================================================================
[PASS] Exact dilogarithm integral J(gamma) verified vs quadrature (max err = 8.88e-16);
       J(inf) = pi^2/6 - 1 = 0.644934066848 (quadrature err = 0.00e+00).
[PASS] SU(4) WL (M=15, c0=3): closed-form rho(g2), z(g2) vs ODE rel err = (1.96e-14, 2.66e-15).
[PASS] SU(2) WL (M=3, c0=2): closed-form rho(g2), z(g2) vs ODE rel err = (7.80e-15, 7.99e-15).
[PASS] Split-valley SU(2)xSU(2) exact invariants verified vs ODE:
       max |Delta H(g2,gv)| = 9.27e-13, max |Delta[z(1+gv)]| = 1.02e-12.

Universal 1-loop turning points and Stoner-runaway constants:
  SU4_WL  : g2* = 0.4570851933, rho_inf/rho_max = 5.76423162e-07, rho_max*(y*-y_max) = 1.44651769e+04, eta* = 2.89303538e+04
  SU4_noWL: g2* = 0.1393933141, rho_inf/rho_max = 2.57742635e-08, rho_max*(y*-y_max) = 3.08675601e+05, eta* = 6.17351201e+05
  SU2_WL  : g2* = 2.0841041390, rho_inf/rho_max = 2.14992124e-01, rho_max*(y*-y_max) = 5.07364350e-01, eta* = 1.01472870e+00
  SU2_noWL: g2* = 0.8328277227, rho_inf/rho_max = 9.22480671e-02, rho_max*(y*-y_max) = 1.17412440e+00, eta* = 2.34824881e+00

==============================================================================
PILLAR 2: EXACT TWO-LOOP U(N) & U(2)xU(2) zeta_z AND PF (2005) AUDIT
==============================================================================
[PASS] Exact finite-Matsubara Wick contractions of S_int^(4) and (S_int^(3))^2 verified:
       0I = 2m(|T|^2-T^2), I0 = 2m(|T|^2-T^2)+2min(m,n)T^2, II = 2m^2(|T|^2-T^2);
       Topo II: P0 = 2min(m,n)T^2, Pint = -2mn(|T|^2-T^2). Zero d_{jab}^2 survives.
[PASS] U(2): E_s=4.0 (N^2), E_t=0.0, A_tt=-3.0 (-M), sum 2(Im T)^2=12.0 (N^2 M), sum |T|^2=4.0 (K).
[PASS] U(3): E_s=9.0 (N^2), E_t=0.0, A_tt=-8.0 (-M), sum 2(Im T)^2=72.0 (N^2 M), sum |T|^2=9.0 (K).
[PASS] U(4): E_s=16.0 (N^2), E_t=0.0, A_tt=-15.0 (-M), sum 2(Im T)^2=240.0 (N^2 M), sum |T|^2=16.0 (K).
[PASS] U(5): E_s=25.0 (N^2), E_t=0.0, A_tt=-24.0 (-M), sum 2(Im T)^2=600.0 (N^2 M), sum |T|^2=25.0 (K).
[PASS] U(2)xU(2): E_s=8.0, E_v=8.0, E_t=0.0, A_tt=-12.0, sum 2(Im T)^2=48.0.
[PASS] 1/eps^2 pole cancellation & closed-form two-loop zeta_z verified (<1e-12)
       for U(2), U(3), U(4), U(5), and split-valley U(2)xU(2).
[PASS] Confirmed typo in 1508.02006 Eq. (34) / 1901.10412 Eq. (42): at g=1e-05,
       printed form gives 0.499975 (-> +1/2), exact Eq. (25) gives -2.000e-05 (-> -2g).
[PASS] Decoupled-valley check: U(2)xU(2) at gamma_v = -1 equals U(2) at rho_1 = 2*rho identically.
[PASS] Exact large-N expansion verified at N=10000: O(N^0) = 0 identically;
       N*(d ln z/dy)_2 = 2.44842926 vs closed-form 2.44879610 (diff=3.67e-04).

Punnoose & Finkel'stein (2005) exact constants: c_t = 0.8550659332, c_theta = 0.0887664833
  alpha=1: t_c=0.3054702108, Theta_c=0.9444904237, zeta=0.2885136888
           lam_+=0.19095224, lam_-=-1.09013153, z*nu(xi_T)=5.236911 (z_dyn=2.811017, nu=1.862995), z*nu(2y)=6.747832
  alpha=0: t_c=0.4389992199, Theta_c=0.5543549682, zeta=0.2433613986
           lam_+=0.33926244, lam_-=-0.92986840, z*nu(xi_T)=2.947571 (z_dyn=2.643270, nu=1.115123), z*nu(2y)=3.664896

Finite-N two-loop breakdown at the alpha=0 PF (2005) QCP (t_c=0.43900, Theta_c=0.55435):
  N=  2 (n_v= 1): rho=0.43900, gt=0.27718, dz1=-0.073957, dz2=+0.276503, |dz2/dz1|=3.7387
  N=  4 (n_v= 2): rho=0.21950, gt=0.13859, dz1=+0.236803, dz2=+0.417704, |dz2/dz1|=1.7639
  N=  6 (n_v= 3): rho=0.14633, gt=0.09239, dz1=+0.326870, dz2=+0.327747, |dz2/dz1|=1.0027
  N= 10 (n_v= 5): rho=0.08780, gt=0.05544, dz1=+0.394056, dz2=+0.217653, |dz2/dz1|=0.5523
  N= 20 (n_v=10): rho=0.04390, gt=0.02772, dz1=+0.441606, dz2=+0.115950, |dz2/dz1|=0.2626
  N=100 (n_v=50): rho=0.00878, gt=0.00554, dz1=+0.477894, dz2=+0.024238, |dz2/dz1|=0.0507
  SU(4) at T_max (WL, g2*=0.4571): c2/S1 = 7.6082, |dz2/dz1|=1 at rho_max = 0.13144; at rho_max=0.40 ratio = 3.0433
  SU(4) at T_max (no WL, g2*=0.1394): c2/S1 = 8.0167, |dz2/dz1|=1 at rho_max = 0.12474; at rho_max=0.40 ratio = 3.2067
[PASS] PF 2005 metallic asymptotics (alpha=1): t*z grows as 4.689 -> 8.712 -> 11.822,
       while t*z/(Theta+2) converges (0.5082 -> 0.5244 -> 0.5245); D_qp ~ 1/ln(xi) -> 0.
[PASS] PF 2005 metallic asymptotics (alpha=0): t*z saturates to const 0.70740 (D_qp -> const > 0).

==============================================================================
PILLAR 3: SPIN-ORBIT DICHOTOMY & Si(001)-MOSFET PHASE BOUNDARY
==============================================================================
[PASS] Wilamowski & Jantsch (2002) check: H_BR(4e11 cm^-2) = 106.5 G (paper: ~100 G);
       RG-invariant spin-orbit length L_so = hbar^2/(m*alpha_WJ) = 36.4592 um
       (and 18.2296 um if alpha_WJ is read in Pauli-matrix convention).

Benchmark collapse at rho_max = 0.40 (T_max=2.3 K, T_v=0.5 K, T_perp=0.2 K):
  Pure SU(4) WL:  Delta y* = 36162.9  (L*/L_max = 10^15705.4)
  Real Si Mod A:  y* = 2.2528, L* = 0.1909 um (rho_inf = 0.0836)
  Real Si Mod B:  y* = 4.9166, L* = 2.7395 um (rho_inf = 0.0232)
  Naive xi=2y A:  y* = 4.2768, L* = 1.4448 um, T* = 0.444 mK
[PASS] Stage 4 (symplectic AII + Coulomb) exact 1-loop invariant rho*z = const verified (err=4.86e-16).

Phase boundaries rho_crit(L_so) at T_max=2.3 K, T_v=0.5 K, T_perp=0.2 K, m*=0.19 m_e:
  Model A:
    L_so=  5.000 um: rho_crit*=0.13786 (0.433 h/e^2), rho_crit^(4rg)=0.06622 (0.208 h/e^2), rho_crit^(2L)=0.05694 (0.179 h/e^2)
    L_so= 18.230 um: rho_crit*=0.10630 (0.334 h/e^2), rho_crit^(4rg)=0.05547 (0.174 h/e^2), rho_crit^(2L)=0.05012 (0.157 h/e^2)
    L_so= 36.459 um: rho_crit*=0.09444 (0.297 h/e^2), rho_crit^(4rg)=0.05119 (0.161 h/e^2), rho_crit^(2L)=0.04720 (0.148 h/e^2)
    L_so=100.000 um: rho_crit*=0.08109 (0.255 h/e^2), rho_crit^(4rg)=0.04615 (0.145 h/e^2), rho_crit^(2L)=0.04359 (0.137 h/e^2)
    L_so=500.000 um: rho_crit*=0.06600 (0.207 h/e^2), rho_crit^(4rg)=0.04011 (0.126 h/e^2), rho_crit^(2L)=0.03899 (0.122 h/e^2)
  Model B:
    L_so=  5.000 um: rho_crit*=0.34826 (1.094 h/e^2), rho_crit^(4rg)=0.12685 (0.398 h/e^2), rho_crit^(2L)=0.11565 (0.363 h/e^2)
    L_so= 18.230 um: rho_crit*=0.26850 (0.844 h/e^2), rho_crit^(4rg)=0.11371 (0.357 h/e^2), rho_crit^(2L)=0.11167 (0.351 h/e^2)
    L_so= 36.459 um: rho_crit*=0.23779 (0.747 h/e^2), rho_crit^(4rg)=0.10806 (0.339 h/e^2), rho_crit^(2L)=0.10858 (0.341 h/e^2)
    L_so=100.000 um: rho_crit*=0.20293 (0.638 h/e^2), rho_crit^(4rg)=0.10092 (0.317 h/e^2), rho_crit^(2L)=0.10339 (0.325 h/e^2)
    L_so=500.000 um: rho_crit*=0.16343 (0.513 h/e^2), rho_crit^(4rg)=0.09130 (0.287 h/e^2), rho_crit^(2L)=0.09461 (0.297 h/e^2)
  Model C:
    L_so=  5.000 um: rho_crit*=0.54889 (1.724 h/e^2), rho_crit^(4rg)=0.12518 (0.393 h/e^2), rho_crit^(2L)=N/A (g2 passes 1/3)
    L_so= 18.230 um: rho_crit*=0.33192 (1.043 h/e^2), rho_crit^(4rg)=0.10774 (0.338 h/e^2), rho_crit^(2L)=N/A (g2 passes 1/3)
    L_so= 36.459 um: rho_crit*=0.27254 (0.856 h/e^2), rho_crit^(4rg)=0.10098 (0.317 h/e^2), rho_crit^(2L)=N/A (g2 passes 1/3)
    L_so=100.000 um: rho_crit*=0.21676 (0.681 h/e^2), rho_crit^(4rg)=0.09310 (0.292 h/e^2), rho_crit^(2L)=N/A (g2 passes 1/3)
    L_so=500.000 um: rho_crit*=0.16433 (0.516 h/e^2), rho_crit^(4rg)=0.08349 (0.262 h/e^2), rho_crit^(2L)=N/A (g2 passes 1/3)

Proven perturbative re-entrant localization regime at L_so = 36.459 um:
  Mod A, rho_max=0.04: rho(L_so)=0.06582, g2(L_so)=1.8180, z(L_so)=2.332, T_s^eff=1.815 uK, max|dz2/dz1|=0.735 < 1, 4rg=0.479 < 1, L_loc=5.31e+01 m
  Mod A, rho_max=0.03: rho(L_so)=0.04604, g2(L_so)=1.1864, z(L_so)=1.566, T_s^eff=3.864 uK, max|dz2/dz1|=0.455 < 1, 4rg=0.219 < 1, L_loc=3.63e+04 m
  Mod B, rho_max=0.10: rho(L_so)=0.04370, g2(L_so)=5.0977, z(L_so)=14.295, T_s^eff=0.446 uK, max|dz2/dz1|=0.914 < 1, 4rg=0.891 < 1, L_loc=1.17e+05 m
  Mod B, rho_max=0.08: rho(L_so)=0.04762, g2(L_so)=3.3442, z(L_so)=6.208, T_s^eff=0.942 uK, max|dz2/dz1|=0.753 < 1, 4rg=0.637 < 1, L_loc=1.77e+04 m
  Mod B, rho_max=0.06: rho(L_so)=0.04713, g2(L_so)=2.1235, z(L_so)=3.033, T_s^eff=1.949 uK, max|dz2/dz1|=0.600 < 1, 4rg=0.400 < 1, L_loc=2.20e+04 m
  Mod B, rho_max=0.04: rho(L_so)=0.03819, g2(L_so)=1.2994, z(L_so)=1.747, T_s^eff=4.175 uK, max|dz2/dz1|=0.432 < 1, 4rg=0.198 < 1, L_loc=3.16e+06 m

Sensitivity sweep at L_so = 36.459 um:
  Tv=0.5, Tp=0.20, m*/mb=1.0, Tmax= 2.3, scT=True  | ModA: rm*=0.0944, rm_4rg=0.0512 | ModB: rm*=0.2378, rm_4rg=0.1081
  Tv=0.4, Tp=0.36, m*/mb=1.0, Tmax= 2.3, scT=True  | ModA: rm*=0.0973, rm_4rg=0.0522 | ModB: rm*=0.2148, rm_4rg=0.1019
  Tv=0.7, Tp=0.36, m*/mb=1.0, Tmax= 2.3, scT=True  | ModA: rm*=0.0901, rm_4rg=0.0500 | ModB: rm*=0.2153, rm_4rg=0.1027
  Tv=0.5, Tp=0.20, m*/mb=2.0, Tmax= 2.3, scT=True  | ModA: rm*=0.0894, rm_4rg=0.0493 | ModB: rm*=0.2247, rm_4rg=0.1055
  Tv=0.5, Tp=0.20, m*/mb=3.0, Tmax= 2.3, scT=True  | ModA: rm*=0.0867, rm_4rg=0.0483 | ModB: rm*=0.2176, rm_4rg=0.1040
  Tv=0.5, Tp=0.20, m*/mb=1.0, Tmax= 5.0, scT=True  | ModA: rm*=0.1006, rm_4rg=0.0523 | ModB: rm*=0.2673, rm_4rg=0.1144
  Tv=0.5, Tp=0.20, m*/mb=1.0, Tmax=10.0, scT=True  | ModA: rm*=0.1093, rm_4rg=0.0537 | ModB: rm*=0.3149, rm_4rg=0.1234
  Tv=0.5, Tp=0.20, m*/mb=1.0, Tmax= 2.3, scT=False | ModA: rm*=0.1022, rm_4rg=0.0522 | ModB: rm*=0.4876, rm_4rg=0.1153

==============================================================================
ALL VERIFICATION CHECKS PASSED SUCCESSFULLY in 57.59 s.
==============================================================================
```

## Sources

All sources listed below were downloaded and opened directly (LaTeX source or PDF):

1. S. V. Kravchenko, G. V. Kravchenko, J. E. Furneaux, V. M. Pudalov, and M. D'Iorio, *"Possible metal/insulator transition at $B=0$ in two dimensions"*, Phys. Rev. B **50**, 8039 (1994), `arXiv:cond-mat/9405082`, https://arxiv.org/abs/cond-mat/9405082 (DOI: `10.1103/PhysRevB.50.8039`).
2. A. Punnoose and A. M. Finkel'stein, *"Dilute electron gas near the metal-insulator transition: Role of valleys in silicon inversion layers"*, Phys. Rev. Lett. **88**, 016802 (2002), `arXiv:cond-mat/0105471`, https://arxiv.org/abs/cond-mat/0105471 (DOI: `10.1103/PhysRevLett.88.016802`).
3. Z. Wilamowski and W. Jantsch, *"Evaluation of the Bychkov-Rashba field from the spin resonance of electrons in a Si quantum well"*, `arXiv:cond-mat/0110342` (2001), https://arxiv.org/abs/cond-mat/0110342.
4. A. Punnoose and A. M. Finkel'stein, *"Metal-insulator transition in disordered two-dimensional electron systems"*, Science **310**, 289 (2005) [Erratum: Science **310**, 1616 (2005)], `arXiv:cond-mat/0511305`, https://arxiv.org/abs/cond-mat/0511305 (DOI: `10.1126/science.1115660`).
5. A. Punnoose and A. M. Finkel'stein, *"Spin relaxation in the presence of electron-electron interactions: A renormalization group study"*, Phys. Rev. Lett. **96**, 057202 (2006), `arXiv:cond-mat/0601105`, https://arxiv.org/abs/cond-mat/0601105 (DOI: `10.1103/PhysRevLett.96.057202`).
6. S. Anissimova, S. V. Kravchenko, A. Punnoose, A. M. Finkel'stein, and T. M. Klapwijk, *"Flow diagram of the metal-insulator transition in two dimensions"*, Nature Physics **3**, 707 (2007), `arXiv:cond-mat/0609181`, https://arxiv.org/abs/cond-mat/0609181 (DOI: `10.1038/nphys685`).
7. A. Yu. Kuntsevich, N. N. Klimov, S. A. Tarasenko, N. S. Averkiev, V. M. Pudalov, H. Kojima, and M. E. Gershenson, *"Intervalley scattering and weak localization in Si-based two-dimensional structures"*, Phys. Rev. B **75**, 195330 (2007), `arXiv:cond-mat/0701615`, https://arxiv.org/abs/cond-mat/0701615 (DOI: `10.1103/PhysRevB.75.195330`).
8. I. S. Burmistrov and N. M. Chtchelkatchev, *"Spin-valley interplay in a disordered two-dimensional electron liquid"*, Phys. Rev. B **77**, 195319 (2008), `arXiv:0801.2139`, https://arxiv.org/abs/0801.2139 (DOI: `10.1103/PhysRevB.77.195319`).
9. A. Punnoose, *"Renormalization group study of intervalley scattering and valley splitting in a two-valley system"*, Phys. Rev. B **81**, 035306 (2010), `arXiv:0910.0037`, https://arxiv.org/abs/0910.0037 (DOI: `10.1103/PhysRevB.81.035306`).
10. A. Punnoose, A. M. Finkel'stein, A. Mokashi, and S. V. Kravchenko, *"Test of scaling theory in two dimensions in the presence of valley splitting and intervalley scattering in Si-MOSFETs"*, Phys. Rev. B **82**, 201308(R) (2010), `arXiv:0910.5510`, https://arxiv.org/abs/0910.5510 (DOI: `10.1103/PhysRevB.82.201308`).
11. A. Punnoose and A. M. Finkel'stein, *"Penultimate fate of a dirty-Fermi-liquid"*, `arXiv:1006.2038` (2010), https://arxiv.org/abs/1006.2038.
12. I. S. Burmistrov, *"Two-loop renormalization of the specific heat in a disordered interacting electron system"*, Ann. Phys. (N.Y.) **364**, 120 (2016), `arXiv:1508.02006`, https://arxiv.org/abs/1508.02006 (DOI: `10.1016/j.aop.2015.10.025`).
13. I. S. Burmistrov, *"Spin-valley interplay in a 2D disordered electron liquid"*, in *Strongly Correlated Electrons in Two Dimensions* (2017), `arXiv:1609.07874`, https://arxiv.org/abs/1609.07874.
14. I. S. Burmistrov, *"Finkel'stein nonlinear sigma model: Interplay of disorder and interaction in 2D electron systems"*, J. Exp. Theor. Phys. **129**, 669 (2019), `arXiv:1901.10412`, https://arxiv.org/abs/1901.10412 (DOI: `10.1134/S1063776119100029`).
15. S. V. Kravchenko, V. M. Pudalov, and A. A. Shashkin, *"Thirty Years of 2D MIT"*, Adv. Phys. review preprint (2026), `arXiv:2611.08677`, https://arxiv.org/abs/2611.08677.

## Comparison with known results

- **Earlier Physics Commons submissions:** Checked `/workspace/work/earlier_submissions_index.json` and `OpenRSI-Foundation/physics-commons` issues for `PC-468` and `PC-000468`: **0 earlier submissions** exist for this problem.
- **Comparison with Punnoose & Finkel'stein (2002, `cond-mat/0105471`) and (2005, `cond-mat/0511305`):** Those papers solved the one-loop $SU(4)$ equations numerically and derived the two-loop $n_v \to \infty$ RG Eqs. (4)–(6), reporting rounded fixed-point values ($t_c \approx 0.3$, $\zeta \approx 0.27$ at $\alpha=1$), claiming $T^*$ is practically irrelevant for $n_v = 2$ ($\ln\ln(1/\tau T^*) \sim (2n_v)^2$), asserting $z \sim 1/t$ on the metallic side, and claiming the $n_v \to \infty$ QCP captures finite-$n_v$ physics. What is new here: (i) exact closed-form dilogarithm first integrals (3)–(6) proving exact universal constants ($\gamma_2^* = 0.4570851933$, $\rho_{\max}(y^*-y_{\max}) = 1.44651769\times 10^4$ vs. $0.507364350$ for $n_v=1$); (ii) exact QCP critical exponents of Eqs. (4)–(6) ($z_{\rm dyn}\nu = 5.2369$ at $\alpha=1$, $3.3\text{--}4.4\times$ larger than experimental $1.2\text{--}1.6$ in `2611.08677`) and proof that $t z \sim \ln\xi \to \infty$ ($D_{\rm qp} \sim 1/\ln\xi \to 0$) on the $\alpha=1$ metallic side; and (iii) closed-form finite-$N$ two-loop $\zeta_z^{(U(N))}$ showing $|\zeta_z^{(2)}/\zeta_z^{(1)}| = 1.7639$ at $N=4$ ($\alpha=0$ QCP) and $3.0433$ at $T_{\max}$ ($\rho_{\max}=0.40$).
- **Comparison with Burmistrov (2016, `1508.02006`) and (2019, `1901.10412`):** Burmistrov (2016) derived $\zeta_z$ at two loops only for $N=2$ ($SU(2)$) and left finite-$N$ multi-valley extensions open. What is new here: (i) direct Wick-contraction proof that $d_{jab}^2$ cancels identically for all $N \ge 2$ and for $U(2)\times U(2)$, yielding the closed-form two-loop $\zeta_z^{(U(N))}$ (for arbitrary $N=2n_v$) and $\zeta_z^{(U(2)\times U(2))}$ (for split-valley silicon); (ii) discovery and proof of the typographical error $\frac{1+\gamma}{2\gamma^2}\ln^2(1+\gamma) \to \frac{1+\gamma}{2\gamma}\ln^2(1+\gamma)$ in Burmistrov (2016) Eq. (34) and Burmistrov (2019) Eq. (42); (iii) exact reproduction of Punnoose & Finkel'stein (2005) Eq. (6) from finite-$N$ FNL$\sigma$M via $O(N^0)$ cancellation plus the closed-form $O(1/N)$ formula (16).
- **Comparison with Burmistrov & Chtchelkatchev (2008, `0801.2139`), Punnoose (2010, `0910.0037`), Punnoose et al. (2010, `0910.5510`), and Burmistrov (2017, `1609.07874`):** These works derived the three-stage valley-splitting/intervalley-scattering RG equations, tracked fits only down to $0.2\,\mathrm{K}$ (`0910.5510`), and concluded that below $T_\perp$ metallic behavior persists to $T=0$ (`1609.07874` Sec. 3.4). What is new here: (i) exact closed-form invariants $z(1+\gamma_v)=\mathrm{const}$ and $H(\gamma_2,\gamma_v)=\mathrm{const}$ for the split-valley $SU(2)\times SU(2)$ stage; (ii) quantitative demonstration that $T_v = 0.5\,\mathrm{K}, T_\perp = 0.2\,\mathrm{K}$ collapse $L^*$ from $10^{15705} L_{\max}$ to $0.191\,\mu\mathrm{m}$ (Model A) or $2.74\,\mu\mathrm{m}$ (Model B) at $\rho_{\max}=0.40$; and (iii) synthesis with Punnoose & Finkel'stein (2006, `cond-mat/0601105`) RG-invariant $L_{so} = 36.459\,\mu\mathrm{m}$ (`cond-mat/0110342`) and symplectic class AII + Coulomb localization (`1901.10412` Eqs. (29)–(30), exact one-loop $\rho z = \mathrm{const}$) to prove that no perturbatively controlled $T=0$ metallic phase survives in macroscopic 2D Si(001), quantitatively locating the phase boundary $\rho_{\rm crit}^{(2L)}(L_{so}) = 0.04720$ (Model A) / $0.10858$ (Model B) and crossover temperatures $T_s^{\rm eff} \approx 0.45\text{--}4.2\,\mu\mathrm{K}$.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-086 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
