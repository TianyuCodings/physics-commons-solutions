# PC-6553: Test of cycle-independent coalescence dispersion in electroplated tin

## Result

We establish a complete analytical, stochastic-kinetic, and empirical resolution of the cycle-independent coalescence dispersion question for electroplated tin (PC-006553 / PC-6553), extending well beyond both the heuristic cycle model of Oudat, Borra, Georgiev, and Karpov (`arXiv:1806.03515`) and the one-dimensional / single-cycle two-dimensional analysis of GitHub submission `#12094`:

1. **Universal Correlation–Stationarity Dichotomy and Scaling-Range Classification.** For any positive stochastic count sequence $\{n_i\}_{i \ge 0}$ with constant mean reduction factor $k_i \equiv \mathbb{E}[n_{i-1}]/\mathbb{E}[n_i] = k > 1$, $\beta_i \equiv (\mathbb{E}[n_{i-1}] - \mathbb{E}[n_i])/\sigma_i = (k-1)\mathbb{E}[n_i]/\sigma_i$, and log-increments $\Delta_i \equiv \ln(n_{i-1}/n_i)$:
   - **No joint validity of all four assumptions of `arXiv:1806.03515`:** Constant $\beta_i$ and stationary log-count variance $\mathrm{Var}(\ln n_i) \to v_0 \in (0,\infty)$ together with constant increment variance $\mathrm{Var}(\Delta_i) \to v_\Delta > 0$ mathematically force strong negative inter-cycle correlations satisfying the Cesàro sum rule $\sum_{\ell=1}^{\infty}\mathrm{Corr}(\Delta_i,\Delta_{i+\ell}) = -\frac{1}{2}$, which saturates $\mathrm{Var}(\ln n_M) = O(1)$ and forbids the additive central-limit scaling $\Delta_M = M v_\Delta$ used to derive Eq. (5) of `arXiv:1806.03515`. Conversely, weakly correlated increments ($\sup_i \sum_{\ell \ge 1}|\rho_{i,i+\ell}| \le \rho_{\max} < \frac{1}{2}$) with constant $v_\Delta > 0$ force $\mathrm{Var}(\ln n_M) \ge (1 - 2\rho_{\max})M v_\Delta \to \infty$ and $\beta_M \to 0$.
   - **Three explicit kinetic regimes:**
     - *(i) Deterministic extensive aggregation and 2D polycrystalline grain coarsening* ($\dot{\phi} = -\kappa \phi^\gamma$ with $\phi = \mathbb{E}[n]/N_0$, Fano factor $F_i = \mathrm{Var}(n_i)/\mathbb{E}[n_i] = O(1)$): **No macroscopic constant-$\beta$ scaling range exists.** Under constant $k > 1$, $\beta_i \propto \sqrt{N_0}k^{-i/2}$ decays exponentially and $\mathrm{Var}(\ln n_i) \propto k^i/N_0$ grows exponentially; keeping $\beta_i$ constant within relative tolerance $\varepsilon$ restricts total area growth to $k^{\Delta M} \le (1+\varepsilon)^2$ independent of $N_0$. In the van Kampen $\Omega$-expansion, $F(\phi) = (1 - \phi^{2\gamma-1})/(2\gamma-1)$, inter-cycle increments for $\gamma > 1$ are negatively correlated ($\rho_\ell < 0$), and the cumulative variance ratio $\sum_{i=1}^M \mathrm{Var}(\Delta_i)/\mathrm{Var}(\ln n_M) \to (1 + k^{-1} - 2k^{-\gamma})/(1 - k^{-1}) \to 2\gamma - 1$ as $k \to 1^+$. Exact finite-$N_0$ Kolmogorov ODE integration ($K=1$, $N_0=512$) confirms this to $< 0.40\%$ error; exact Gillespie Marcus–Lushnikov simulations of four physical kernels ($K=1$, $K=(s+g)/2$, 2D perimeter $K=(s^{1/2}+g^{1/2})/2$, 2D diffusive $K=(s^{1/2}+g^{1/2})(s^{-1/2}+g^{-1/2})/4$) and multi-cycle 2D triangular-lattice polycrystalline Potts simulations (isotropic and Read–Shockley misorientation-dependent, $L = 96, 144, 192$) confirm the same scaling.
     - *(ii) Fluctuating-rate multiplicative coalescence with $\gamma = 1$:* Constant $k$, constant $\mathrm{Var}(\Delta_i)$, and $\rho_\ell = 0$ occur for $N_0 \to \infty$, but $\mathrm{Var}(\ln n_i) = i\,\mathrm{Var}(\Delta_i)$ grows linearly and $\beta_i$ decays exponentially to $0$; fixed-$M$ diameters are ordinary log-normal rather than modified log-normal.
     - *(iii) Fluctuating-rate power-law coarsening with $\gamma > 1$ on geometric cycles $\Delta t_i \propto k^{(\gamma-1)i}$:* **A genuine scaling window $n_* \ll \mathbb{E}[n_i] \ll N_0$ exists**—with explicit crossover $n_* = \frac{(\gamma-1)^2(k^{\gamma-1}+1)}{(2\gamma-1)c_\kappa^2(k^{\gamma-1}-1)}$—in which $k_i$, $\beta_i$, $\mathrm{Var}(\ln n_i)$, and $\mathrm{Var}(\Delta_i)$ are all simultaneously constant. Yet inside this plateau (verified directly at $N_0=16{,}384$, $c_\kappa=0.25$, $n_*=16.0$: $\beta_i \in [6.50, 6.99]$, $\mathrm{Var}(\ln n_i) \in [0.0198, 0.0235]$ across cycles $2$–$7$), the increments obey an AR(1) negative correlation law $\rho_1 = -(1 - k^{-(\gamma-1)})/2 = -0.250$ and $\sum_{\ell \ge 1}\rho_\ell = -0.50$ (observed $-0.482$ to $-0.538$), saturating $\mathrm{Var}(\ln n_M)$ instead of generating Eq. (5).

2. **Resolution of Mathematical and Parameter Discrepancies in `arXiv:1806.03515`.**
   - Eq. (9) of `arXiv:1806.03515` drops a factor of $(k-1)$: $\alpha = \frac{(k-1)^2}{\beta^2 \ln k} = \frac{k-1}{\beta^2}[1 + \frac{k-1}{2} + O((k-1)^2)] \neq \frac{1}{\beta^2}$ as $k \to 1^+$ (equality $(k-1)^2/\ln k = 1$ holds only at $k = 1.746882$).
   - Sub-pixel digitization of all five unimodal histograms in Figs. 4–5 of `arXiv:1806.03515` ($N = 13{,}144$ total grains and whiskers) and inspection of Panashchenko (2009, Fig. 60) show that Table I reports log standard deviation $\sigma$ (not variance $\Delta$) and mixes median diameters $e^\mu$ in $\mu\text{m}$ (`GEP`, `WEP`, `GEV`, `WEV`) with dimensionless $\ln(\text{median})$ (`WEP6 = 1.17 = \ln 3.22`, `GEP2 = 1.27`).
   - Direct fits to the red dashed Eq. (5) curves plotted in Fig. 4 ($X_0 = 0.05\,\mu\text{m}$) yield $\alpha = 0.0255$ (`WEP`), $0.0292$ (`WEV`), $0.0492$ (`GEP`), and $0.0513$ (`GEV`)—$2$–$5\times$ smaller than the $\alpha \sim 0.10$–$0.15$ reported in the text (for which Generalized Inverse Gaussian exact moments give an unphysically wide $\mathrm{SD}(\ln X) = 0.854$–$1.076$).

3. **Predicted Dispersion and Quantitative Empirical Tail Tests ($N = 13{,}144$).**
   - Explicit self-similar 2D kinetics predict $N_0$-independent, exponentially bounded upper tails: 2D isotropic Potts ($q \approx 0.78$) gives $\mathrm{SD}(\ln d) = 0.503$ and survival $S(>1.5m, >2.0m, >2.5m) = (0.169, 0.0345, 0.0035)$; 2D diffusive Marcus–Lushnikov gives $\mathrm{SD}(\ln X) = 0.509$ and $(0.194, 0.0476, 0.0082)$; 2D Read–Shockley Potts ($q = 0.725$) broadens the tail to $\mathrm{SD}(\ln d) = 0.558$ and $(0.218, 0.0745, 0.0214)$ while remaining sub-power-law.
   - Across all three large experimental tin grain datasets (`GEP` $N=2834$, `GEP2` $N=1510$, `GEV` $N=8617$), Oudat et al.'s modified log-normal Eq. (5) is decisively rejected even at its free MLE $\alpha$ ($\Delta\mathrm{AIC} = +422.5$, $+298.8$, $+357.0$ on full support; $+370.1$, $+174.7$, $+198.1$ on truncated support), vastly overpredicting upper-tail counts (e.g., on `GEP` for $d \ge 0.543\,\mu\text{m}$ [$2.00\times$ median]: 42 observed vs 148.4 predicted by Eq. (5) MLE, $p = 1.3\times 10^{-25}$, vs 44.7 by Gamma, $p = 0.76$). On electroplated grains `GEP2`, zero-free-shape-parameter 2D isotropic Potts beats 2-parameter log-normal by $\Delta\mathrm{AIC} = 110.3$ and matches every upper-tail cutoff ($p = 0.80, 0.44, 1.00$ at $1.60, 2.05, 2.60\times$ median).
   - On electroplated tin whiskers (`WEP`, $N=99$), ordinary log-normal ($\sigma = 0.395$) and Eq. (5) at its true MLE $\alpha = 0.0235$ (steep asymptotic density exponent $1 + 1/(4\alpha) = 11.65$) are statistically indistinguishable ($\Delta\mathrm{AIC} = 0.06$), whereas Oudat et al.'s claimed $\alpha = 0.10$ (power-law exponent $3.50$) is strongly rejected ($\Delta\mathrm{AIC} = +65.4$; 6 observed vs 23.4 predicted at $D \ge 2.70\,\mu\text{m}$, $p = 4.7\times 10^{-6}$, and 0 vs 17.8 at $D \ge 3.30\,\mu\text{m}$, $p = 4.1\times 10^{-9}$). The 1D-row / constant-kernel Rayleigh limit ($\mathrm{SD}(\ln X) = 0.641$) is rejected on all five datasets ($\Delta\mathrm{AIC} = +20.3$ to $+1036.6$).

## Claim

full solution

## Which open part

This solution directly addresses the full problem posed in PC-006553 (PC-6553): determining whether an explicit aggregation/coarsening process appropriate to electroplated tin admits a scaling range where $\beta_i$ and the per-cycle logarithmic variance are constant, deriving the scaling of count fluctuations and inter-cycle increment correlations, predicting the resulting diameter dispersion and upper tail in both mean-field coagulation and multi-cycle 2D polycrystalline grain-growth kinetics, and testing those predictions quantitatively against experimental electroplated-tin grain and whisker size-distribution histograms. It specifically goes beyond both Revision 1 and Revision 2 of prior submission `#12094` by: (1) proving the general Correlation–Stationarity Dichotomy and van Kampen/AR(1) fluctuation theory (including the explicit constant-$\beta$ plateau for fluctuating-rate $\gamma > 1$ coarsening that `#12094`'s fixed-cycle models missed), (2) simulating four continuous-time Marcus–Lushnikov kernels plus curvature-driven 2D polycrystalline Potts grain growth (isotropic and Read–Shockley), (3) resolving the Eq. (9), Table I, and Fig. 4 discrepancies in `arXiv:1806.03515`, and (4) performing quantitative multinomial likelihood and exact-binomial upper-tail tests directly against all five raw digitized tin histograms of `arXiv:1806.03515` ($N = 13{,}144$).

## Derivation

### 1. Audit of `arXiv:1806.03515` Eqs. (1)–(9) and Exact GIG Structure of Eq. (5)

In `arXiv:1806.03515`, Oudat et al. compare the ordinary log-normal density (Eq. (1)),
$$\rho_X(X) = \frac{1}{\sqrt{2\pi\Delta}}\frac{1}{X}\exp\!\left[-\frac{(\ln X - \mu)^2}{2\Delta}\right],$$
against a modified log-normal form obtained by setting $\Delta_M = M\langle[\delta\ln n_i]^2\rangle$ (Eq. (2)), $M = 2\ln(X/X_0)/\ln k$ (Eq. (3)), and $\Delta_M = 2\alpha \ln(X/X_0)$ with $\alpha = \langle[\delta\ln n_i]^2\rangle/\ln k$ (Eq. (4)), giving Eq. (5):
$$\rho_X(X) = \frac{1}{Z X}\exp\!\left[-\frac{(\ln X - \mu)^2}{4\alpha \ln(X/X_0)}\right], \qquad X > X_0.$$

**Exact normalization, moments, and tail of Eq. (5).** Changing variables to $y = \ln(X/X_0) > 0$ with $y_0 = \mu - \ln X_0 > 0$ gives the Generalized Inverse Gaussian ($\mathrm{GIG}$) density
$$p_Y(y) = \frac{e^z}{Z}\exp\!\left(-\frac{y}{4\alpha} - \frac{y_0^2}{4\alpha y}\right), \qquad z \equiv \frac{y_0}{2\alpha}.$$
Using the modified Bessel integral $\int_0^\infty y^{\nu-1} e^{-Ay - B/y}\,dy = 2(B/A)^{\nu/2}K_\nu(2\sqrt{AB})$ with $A = (4\alpha)^{-1}$ and $B = y_0^2/(4\alpha)$, we obtain the closed-form normalization, log-moments, and asymptotic upper-tail survival:
$$Z = 2 y_0 e^z K_1(z), \qquad \mathbb{E}[Y^m] = y_0^m \frac{K_{m+1}(z)}{K_1(z)}, \qquad \mathrm{Var}(\ln X) = y_0^2\left[\frac{K_3(z)}{K_1(z)} - \left(\frac{K_2(z)}{K_1(z)}\right)^2\right],$$
$$S(X) = \mathbb{P}(X > x) \sim \frac{2\alpha}{y_0 K_1(z)}\left(\frac{x}{X_0}\right)^{-1/(4\alpha)} \quad (x \gg e^\mu).$$
For $z \gg 1$, $\mathrm{Var}(\ln X) = 2\alpha y_0 + 6\alpha^2 + O(\alpha^3/y_0)$. Evaluating these exact Bessel expressions at $X_0 = 0.05\,\mu\text{m}$ and median $1.27\,\mu\text{m}$ (`WEP`) yields $\mathrm{SD}(\ln X) = 0.8540$ at $\alpha = 0.10$ and $1.0762$ at $\alpha = 0.15$ (matching `#12094`), whereas the empirical `WEP` dispersion $\sigma \approx 0.395$ requires $\alpha = 0.0235$ ($\mathrm{SD}(\ln X) = 0.3956$, density exponent $1 + 1/(4\alpha) = 11.64$).

**Algebraic error in Eq. (9).** Combining Eqs. (4), (6), and (8) of `arXiv:1806.03515`, namely $\sigma_i/\mathbb{E}[n_i] = (k-1)/\beta$, gives
$$\alpha = \frac{(k-1)^2}{\beta^2 \ln k}.$$
For $k - 1 \ll 1$, $\ln k = (k-1) - \frac{1}{2}(k-1)^2 + O((k-1)^3)$, so
$$\alpha = \frac{k-1}{\beta^2}\left[1 + \frac{k-1}{2} + O((k-1)^2)\right],$$
which vanishes linearly as $k \to 1^+$ rather than tending to $1/\beta^2$ as written in Eq. (9). The factor $(k-1)^2/\ln k$ equals unity only at the isolated finite value $k = 1.746882$.

### 2. Theorem 1: Universal Correlation–Stationarity Dichotomy

Let $\{n_i\}_{i \ge 0}$ be any strictly positive stochastic count sequence with $Y_i \equiv \ln n_i$, cycle log-decrements $\Delta_i \equiv \ln(n_{i-1}/n_i) = Y_{i-1} - Y_i$, mean reduction $k_i \equiv \mathbb{E}[n_{i-1}]/\mathbb{E}[n_i]$, and Fano factor $F_i \equiv \mathrm{Var}(n_i)/\mathbb{E}[n_i]$.

1. **Exact $\beta_i$–CV identity:**
   $$\beta_i \equiv \frac{\mathbb{E}[n_{i-1}] - \mathbb{E}[n_i]}{\sigma_i} = \frac{k_i - 1}{\mathrm{CV}(n_i)} = (k_i - 1)\sqrt{\frac{\mathbb{E}[n_i]}{F_i}}, \qquad \mathrm{CV}(n_i) \equiv \frac{\sigma_i}{\mathbb{E}[n_i]}.$$
   Under constant $k_i = k > 1$, constant $\beta_i = \beta \in (0,\infty)$ is strictly equivalent to constant $\mathrm{CV}(n_i) = (k-1)/\beta$.

2. **Impossibility for extensive kinetics ($F_i = O(1)$):** If $F_i \in [F_{\min}, F_{\max}] \subset (0,\infty)$ while $\mathbb{E}[n_i] = N_0 k^{-i}$, then $\beta_i = \Theta(\sqrt{N_0}\,k^{-i/2})$ decays exponentially with cycle index $i$, and in the small-fluctuation regime $\mathrm{CV}(n_i) \ll 1$, $\mathrm{Var}(\ln n_i) = \mathrm{CV}(n_i)^2[1 + O(\mathrm{CV}^2)] = F_i k^i / N_0$ grows exponentially. If $F_i$ varies slowly near $F_\infty$, keeping $\beta_i$ within a multiplicative band of width $1+\varepsilon$ limits the cycle span $\Delta M$ to $k^{\Delta M/2} \le 1+\varepsilon$, i.e., total area growth $k^{\Delta M} \le (1+\varepsilon)^2$ (diameter growth $\le 1+\varepsilon$), an $O(1)$ window independent of $N_0$. Conversely, choosing adaptive cycle times to enforce constant $\beta_i = \beta$ forces $k_i - 1 = \beta\sqrt{F_i/\mathbb{E}[n_i]}$ to grow as $\mathbb{E}[n_i]^{-1/2}$ while $\mathrm{Var}(\ln n_i) \approx F_i/\mathbb{E}[n_i]$ still grows as $\mathbb{E}[n_i]^{-1}$.

3. **Universal Correlation–Stationarity Dichotomy (arbitrary fluctuations):**
   - *(Stationary branch $\Rightarrow$ strong negative correlations):* Suppose $\mathrm{Var}(Y_i) \to v_0 \in (0,\infty)$ (stationary log-count dispersion) and $\Delta_i$ is asymptotically second-order stationary with $\mathrm{Var}(\Delta_i) \to v_\Delta \in (0,\infty)$ and lag-$\ell$ correlations $\rho_\ell = \lim_{i\to\infty}\mathrm{Corr}(\Delta_i, \Delta_{i+\ell})$. For any block length $L \ge 1$,
     $$\mathrm{Var}(Y_{i+L} - Y_i) = \mathrm{Var}\!\left(\sum_{r=1}^L \Delta_{i+r}\right) \xrightarrow{i\to\infty} L v_\Delta \left[1 + 2\sum_{\ell=1}^{L-1}\left(1 - \frac{\ell}{L}\right)\rho_\ell\right].$$
     By Cauchy–Schwarz, $\mathrm{Var}(Y_{i+L} - Y_i) \le (\sqrt{\mathrm{Var}(Y_{i+L})} + \sqrt{\mathrm{Var}(Y_i)})^2 \to 4 v_0$, uniformly bounded in $L$. Dividing by $L v_\Delta$ and letting $L \to \infty$ gives the exact Cesàro sum rule
     $$\lim_{L\to\infty}\sum_{\ell=1}^{L-1}\left(1 - \frac{\ell}{L}\right)\rho_\ell = -\frac{1}{2} \implies \sum_{\ell=1}^\infty \rho_\ell = -\frac{1}{2} \quad \left(\text{whenever } \sum_{\ell=1}^\infty |\rho_\ell| < \infty\right).$$
     Hence any stationary constant-$\beta$ regime necessarily has strong negative inter-cycle correlations that cancel linear variance accumulation and keep $\mathrm{Var}(\ln n_M) = O(1)$ independent of $M$.
   - *(Weakly correlated branch $\Rightarrow$ $\beta_M \to 0$):* Conversely, if $\mathrm{Var}(\Delta_i) = v_\Delta > 0$ is constant and inter-cycle correlations are weak in the sense $\sup_i \sum_{\ell=1}^\infty |\mathrm{Corr}(\Delta_i, \Delta_{i+\ell})| \le \rho_{\max} < \frac{1}{2}$, then
     $$\mathrm{Var}(\ln n_M) = \sum_{i=1}^M \mathrm{Var}(\Delta_i) + 2\sum_{1\le i < j \le M}\mathrm{Cov}(\Delta_i, \Delta_j) \ge (1 - 2\rho_{\max})M v_\Delta \to \infty.$$
     Under a CLT for $\ln n_M$ (or directly for independent positive cycle factors $n_i = n_{i-1}R_i$ with $\mathrm{CV}(R_i) = c_R > 0$, where $\mathrm{CV}(n_M)^2 = (1 + c_R^2)^M - 1$ identically), $\mathrm{CV}(n_M) \to \infty$ and $\beta_M = (k-1)/\mathrm{CV}(n_M) \to 0$.

Thus no stochastic count process can jointly satisfy constant $k$, constant $\beta_i$, constant per-cycle log-variance, and weak inter-cycle correlations yielding $\Delta_M = M v_\Delta$.

### 3. van Kampen $\Omega$-Expansion for Homogeneous Coagulation and 2D Grain Coarsening

Consider a finite system of $N_0$ initial crystallites or grains evolving by irreversible binary coalescence (continuous-time Marcus–Lushnikov process with homogeneous kernel $K(as, ag) = a^\lambda K(s,g)$, $\lambda \le 1$) or 2D thin-film grain coarsening ($\langle A(t)\rangle \propto t^q$). With cluster fraction $\phi(t) = \mathbb{E}[n(t)]/N_0$, the macroscopic total-count evolution satisfies $\dot{\phi} = -\kappa \phi^\gamma$, where $\gamma = 2 - \lambda$ for Smoluchowski scaling ($\gamma = 2$ for constant $K=1$ and 2D diffusive $K_{\mathrm{diff}} \propto (s^{1/2}+g^{1/2})(s^{-1/2}+g^{-1/2})$; $\gamma = 3/2$ for 2D perimeter $K_{\mathrm{perim}} \propto s^{1/2}+g^{1/2}$; $\gamma = 1$ for additive $K_{\mathrm{add}} \propto s+g$) and $\gamma = 1 + 1/q$ for 2D grain coarsening ($\gamma = 2$ for ideal Mullins $q=1$; $\gamma \approx 2.28$–$2.38$ for 2D Potts $q \approx 0.72$–$0.78$).

**Deterministic-rate van Kampen $\Omega$-expansion.** For the pure death closure $n \to n-1$ at macroscopic rate $N_0 r(\phi) = N_0 \kappa \phi^\gamma$ (exact for $K=1$ and $K=s+g$, where total rate depends only on $n$ and $N_0$), the scaled variance $V(t) \equiv \mathrm{Var}(n(t))/N_0$ obeys $\dot{V} = -2r'(\phi)V + r(\phi)$. Eliminating $t$ via $\dot{\phi} = -r(\phi)$ gives $dV/d\phi = (2\gamma/\phi)V - 1$ with $V(1) = 0$, whose closed-form solution for $\gamma \neq \frac{1}{2}$ is
$$V(\phi) = \frac{\phi}{2\gamma - 1}\left(1 - \phi^{2\gamma - 1}\right) \implies F(\phi) = \frac{\mathrm{Var}(n)}{\mathbb{E}[n]} = \frac{1 - \phi^{2\gamma - 1}}{2\gamma - 1} \xrightarrow{\phi \ll 1} \frac{1}{2\gamma - 1}.$$
Thus additive coagulation ($\gamma = 1$) gives $F(\phi) = 1 - \phi \to 1$ (matching binomial death), whereas constant-kernel and 2D diffusive coagulation ($\gamma = 2$) are strongly sub-Poissonian with $F(\phi) = \frac{1}{3}(1 - \phi^3) \to \frac{1}{3}$, and 2D perimeter coagulation ($\gamma = 3/2$) gives $F(\phi) = \frac{1}{2}(1 - \phi^2) \to \frac{1}{2}$.

**Inter-cycle correlations and cumulative variance suppression.** In the linear noise approximation, the relative fluctuation $X(t) = \delta n(t)/(N_0\phi(t)) \simeq \delta\ln n(t)$ has propagator $\mathbb{E}[X(t_2)\mid X(t_1)] = (\phi(t_2)/\phi(t_1))^{\gamma - 1}X(t_1)$ for $t_2 \ge t_1$. Choosing cycle times $t_i$ so that $\phi_i = k^{-i}$ (requiring equal intervals $\Delta t_i = \kappa^{-1}\ln k$ for $\gamma = 1$, but geometrically growing intervals $\Delta t_i \propto k^{(\gamma-1)i}$ for $\gamma > 1$), we obtain for $\phi_i \ll 1$:
$$\mathrm{Var}(\Delta_i) \simeq \frac{1 + k^{-1} - 2k^{-\gamma}}{(2\gamma - 1)N_0\phi_i}, \qquad \mathrm{Cov}(\Delta_i, \Delta_{i+\ell}) \simeq -\frac{(1 - k^{-(\gamma-1)})(1 - k^{-\gamma})}{(2\gamma - 1)N_0\phi_i}k^{-(\ell-1)(\gamma-1)} \quad (\ell \ge 1),$$
$$\rho_\ell = \mathrm{Corr}(\Delta_i, \Delta_{i+\ell}) \simeq -\frac{(1 - k^{-(\gamma-1)})(1 - k^{-\gamma})}{k^{\ell/2}(1 + k^{-1} - 2k^{-\gamma})}k^{-(\ell-1)(\gamma-1)} < 0 \quad (\gamma > 1),$$
$$\mathcal{R}(k, \gamma) \equiv \lim_{M\to\infty}\frac{\sum_{i=1}^M \mathrm{Var}(\Delta_i)}{\mathrm{Var}(\ln n_M)} = \frac{1 + k^{-1} - 2k^{-\gamma}}{1 - k^{-1}} \xrightarrow{k \to 1^+} 2\gamma - 1.$$
For $\gamma = 1$ (martingale), $\rho_\ell = 0$ and $\mathcal{R} = 1$. For $\gamma = 2, k = 2$, $\rho_1 = -3/(8\sqrt{2}) = -0.2652$ and $\mathcal{R} = 2.000$ (rising to $3$ as $k \to 1^+$); for $\gamma = 3/2, k = 2$, $\rho_1 = -0.169$ and $\mathcal{R} = 1.586$. If instead physical cycle intervals are held constant ($\Delta t_i = \Delta t$) for $\gamma > 1$, then $\phi(t_i) \sim [(\gamma-1)\kappa i\Delta t]^{-1/(\gamma-1)}$, $k_i - 1 \sim [(\gamma-1)i]^{-1}$, and $\beta_i \sim i^{-(1 + 1/(2(\gamma-1)))}$ decays even faster.

### 4. Scaling Window in Fluctuating-Rate Power-Law Coarsening ($\gamma > 1$)

To model cycle-to-cycle annealing or local electric-field rate fluctuations in electroplated tin (`arXiv:1711.05312`), replace $\kappa$ by i.i.d. positive cycle rate multipliers $\kappa_r$ with mean $\bar{\kappa}$ and coefficient of variation $c_\kappa = \sigma_\kappa/\bar{\kappa}$ over geometric cycle durations $\Delta t_r = \tau_0 a^r$ ($a \equiv k^{\gamma-1} > 1$, $\gamma > 1$). Integrating $\phi^{-\gamma}d\phi = -\kappa(t)\,dt$ gives
$$\phi_i^{-(\gamma-1)} - 1 = (\gamma-1)\tau_0 a^i Z_i, \qquad Z_i \equiv \sum_{m=0}^{i-1}\kappa_{i-m} a^{-m}.$$
As $i \to \infty$, $Z_i$ converges to a stationary AR(1) random variable $Z_\infty = \kappa_i + a^{-1}Z_{i-1}$ with $\mathrm{CV}(Z_\infty)^2 = c_\kappa^2 \frac{a-1}{a+1}$. Adding the independent intrinsic finite-$N_0$ variance $F_{\mathrm{int}}/\mathbb{E}[n_i]$ ($F_{\mathrm{int}} = 1/(2\gamma-1)$) yields the total log-count variance in the scaling regime $\phi_i \ll 1$:
$$\mathrm{Var}(\ln n_i) \simeq v_{\mathrm{env}} + \frac{F_{\mathrm{int}}}{\mathbb{E}[n_i]}, \qquad v_{\mathrm{env}} \equiv \frac{\mathrm{Var}(\ln Z_\infty)}{(\gamma-1)^2} \simeq \frac{c_\kappa^2}{(\gamma-1)^2}\frac{k^{\gamma-1}-1}{k^{\gamma-1}+1}.$$
Equating $v_{\mathrm{env}}$ and $F_{\mathrm{int}}/\mathbb{E}[n_i]$ defines the crossover grain count
$$n_* \equiv \frac{F_{\mathrm{int}}}{v_{\mathrm{env}}} \simeq \frac{(\gamma-1)^2(k^{\gamma-1}+1)}{(2\gamma-1)c_\kappa^2(k^{\gamma-1}-1)}.$$
Inside the scaling window $n_* \ll \mathbb{E}[n_i] \ll N_0$, $k_i \to k$, $\mathrm{Var}(\ln n_i) \to v_{\mathrm{env}}$, $\mathrm{Var}(\Delta_i) \to 2(1 - a^{-1})v_{\mathrm{env}}$, and $\beta_i \to (k-1)/\sqrt{v_{\mathrm{env}}}$ are **all simultaneously constant**. However, because $\delta\ln Z_i$ is stationary AR(1) with autoregressive parameter $a^{-1} = k^{-(\gamma-1)}$, the cycle increments satisfy
$$\rho_\ell = -\frac{1 - k^{-(\gamma-1)}}{2}\,k^{-(\ell-1)(\gamma-1)} \quad (\ell \ge 1), \qquad \sum_{\ell=1}^\infty \rho_\ell = -\frac{1}{2},$$
realizing the stationary branch of Theorem 1: $\mathrm{Var}(\ln n_M)$ saturates at $v_{\mathrm{env}}$ rather than growing with $M$, and the individual particle diameter distribution remains governed by the self-similar kernel scaling (only mildly scale-mixed by $Z_\infty$, never acquiring a power-law tail). A genuine power-law upper tail in a multiplicative model requires instead a *random stopping/arrest cycle* $M$ (e.g., geometric/exponential termination rate $\nu$ per cycle applied to $\gamma = 1$ multiplicative growth $\ln(X_M/X_0) \mid M \sim \mathcal{N}(M\mu_1, M\sigma_1^2)$, giving an exponential-in-$\ln X$ / Pareto tail $\rho_X(X) \propto X^{-(1+\zeta)}$ with $\zeta = (\sqrt{\mu_1^2 + 2\nu\sigma_1^2} - \mu_1)/\sigma_1^2$).

### 5. Explicit 2D Spatial Multi-Cycle Polycrystalline Coarsening and Experimental Data Analysis

To model two-dimensional columnar grain coalescence in electroplated tin films without the percolation collapse of `#12094` (whose independent $p = 1/2$ opening on a triangular lattice exceeds the exact bond percolation threshold $p_c = 2\sin(\pi/18) = 0.347296$, putting $\sim 98\%$ of the area into one giant component in a single cycle), we simulate a periodic $L \times L$ triangular-lattice $Q$-state Potts model ($Q = 64$, exact 3-sublattice coloring $(r+c)\bmod 3$ with zero-temperature Glauber tie-breaking) over 5 constant-$k$ ($k \approx 2$) coarsening cycles:
- **Isotropic grain boundary energy** ($J_{ab} = 1 - \delta_{ab}$): $L \in \{96, 144, 192\}$, $t_{\mathrm{MCS}} = [4, 13, 37, 93, 207, 438]$, coarsening exponent $q \approx 0.776$–$0.793$ ($\langle A\rangle \sim t^q$).
- **Anisotropic Read–Shockley misorientation energy** ($\theta_q = 90^\circ q/Q$, $\theta^* = 20^\circ$, $\gamma(\Delta\theta) = (\Delta\theta/\theta^*)[1 - \ln(\Delta\theta/\theta^*)]$ for $\Delta\theta < \theta^*$, modeling preferential coalescence of similarly oriented Sn grains): $L = 144$, $t_{\mathrm{MCS}} = [4, 14, 44, 114, 275, 605]$, slower coarsening $q = 0.725$.

For empirical testing, we digitized integer histogram counts from the original 3225×2472 (`WGD5–8.png`) and 3201×2450 (`WGD10.png`) arXiv PNGs of `arXiv:1806.03515` (`GEP` $N=2834$, `WEP` $N=99$, `GEV` $N=8617$, `WEV` $N=84$, `GEP2` $N=1510$; total $N = 13{,}144$; the bimodal `GEP1` histogram in Fig. 5 left is excluded from unimodal tail testing). OriginPro least-squares fits of these digitized counts reproduce Table I of `arXiv:1806.03515` to $\le 0.01$ (`GEP`: $x_c=0.2728\,\mu\text{m}, w=0.3909$; `WEP`: $1.2698\,\mu\text{m}, 0.3798$; `GEV`: $0.5902\,\mu\text{m}, 0.4696$; `WEV`: $0.7195\,\mu\text{m}, 0.3826$). We evaluate full-support binned multinomial MLE (including zero-count underflow/overflow bins to test predicted probability beyond the observed maximum), truncated-support MLE (observed bins only, checking robustness against tail-cutoff sensitivity), $\Delta\mathrm{AIC}$, $\Delta\mathrm{BIC}$, $G$-test deviance, binned KS distance, and two-sided exact binomial upper-tail tests at $1.5\times, 2.0\times, 2.5\times$ empirical median across seven parametric families and four zero-free-shape-parameter simulated distributions (`Potts2D-Iso`, `Potts2D-RS`, `ML-Diff2D`, `ML-Const`).

## Verification

All analytical identities, finite-$N_0$ Kolmogorov ODE integrations, 4-kernel Gillespie Marcus–Lushnikov simulations, fluctuating-rate plateau simulations, 2D triangular-lattice Potts simulations (isotropic finite-size scaling $L=96, 144, 192$ and Read–Shockley $L=144$), and binned multinomial / upper-tail tests on all five digitized tin datasets are reproduced deterministically by `verify.py` (Python 3 stdlib + `numpy` + `scipy`, no network or external files).

Executed from `/tmp` (`cd /tmp && python3 /workspace/submission/PC-006553/verify.py`): exit code `0`, total elapsed time `101.27 s`. Verbatim output:

```text
==============================================================================
PART 1: ANALYTICAL AUDIT, EQ. (5) GIG MOMENTS, & EXACT FINITE-N0 ODE
==============================================================================

[1A] Oudat et al. Eq. (9): ratio R(k) = (k-1)^2 / ln(k) vs claimed limit 1:
  k=1.010: (k-1)^2/ln(k) = 0.01005  [small-(k-1) exp: 0.01005]
  k=1.050: (k-1)^2/ln(k) = 0.05124  [small-(k-1) exp: 0.05125]
  k=1.100: (k-1)^2/ln(k) = 0.10492  [small-(k-1) exp: 0.10500]
  k=1.200: (k-1)^2/ln(k) = 0.21939  [small-(k-1) exp: 0.22000]
  k=1.500: (k-1)^2/ln(k) = 0.61658  [small-(k-1) exp: 0.62500]
  k=1.792: (k-1)^2/ln(k) = 1.07531  [small-(k-1) exp: 1.10563]
  k=2.000: (k-1)^2/ln(k) = 1.44270  [small-(k-1) exp: 1.50000]
  Exact k where (k-1)^2/ln(k) = 1: k = 1.746882

[1B] Percolation & #12094 benchmarks:
  Triangular-lattice bond percolation p_c = 2*sin(pi/18) = 0.347296 (< 0.5)
  1D row Pr(ell>16) at q=1/2 (k=2):  0.00001526; at q=1/28 (k=28): 0.558845
  1D row Rayleigh limit: SD(ln X) = pi/sqrt(24) = 0.641275, S(1.5, 2.0, 2.5m) = [0.21022, 0.0625, 0.01314]

[1C] Exact GIG normalization/moments of Eq. (5) (X0=0.05 um, median=1.27 um):
  alpha=0.0235: y0=3.1876, SD(ln X)=0.3956, tail_exp(1+1/4a)=11.64, S(1.5m)=0.1647, S(2.0m)=0.0542, S(2.5m)=0.01949
  alpha=0.0255: y0=3.1836, SD(ln X)=0.4126, tail_exp(1+1/4a)=10.80, S(1.5m)=0.1747, S(2.0m)=0.0617, S(2.5m)=0.02380
  alpha=0.0451: y0=3.1441, SD(ln X)=0.5552, tail_exp(1+1/4a)= 6.54, S(1.5m)=0.2418, S(2.0m)=0.1244, S(2.5m)=0.06897
  alpha=0.1000: y0=3.0326, SD(ln X)=0.8540, tail_exp(1+1/4a)= 3.50, S(1.5m)=0.3210, S(2.0m)=0.2220, S(2.5m)=0.16231
  alpha=0.1500: y0=2.9298, SD(ln X)=1.0762, tail_exp(1+1/4a)= 2.67, S(1.5m)=0.3537, S(2.0m)=0.2681, S(2.5m)=0.21305

[1D] Exact Kolmogorov forward ODE vs van Kampen Omega-expansion (K=1, N0=512, k=2):
  cyc 1: E[n]=256.29, F_ex=0.2913 (vK=0.2917), beta_ex= 29.59 (vK= 29.63), Var(ln n)=0.00114 (vK=0.00114)
  cyc 2: E[n]=128.33, F_ex=0.3274 (vK=0.3281), beta_ex= 19.74 (vK= 19.75), Var(ln n)=0.00256 (vK=0.00256)
  cyc 3: E[n]= 64.33, F_ex=0.3313 (vK=0.3327), beta_ex= 13.86 (vK= 13.87), Var(ln n)=0.00520 (vK=0.00520)
  cyc 4: E[n]= 32.34, F_ex=0.3305 (vK=0.3333), beta_ex=  9.79 (vK=  9.80), Var(ln n)=0.01042 (vK=0.01041)
  cyc 5: E[n]= 16.34, F_ex=0.3277 (vK=0.3333), beta_ex=  6.91 (vK=  6.93), Var(ln n)=0.02087 (vK=0.02083)
  cyc 6: E[n]=  8.34, F_ex=0.3219 (vK=0.3333), beta_ex=  4.88 (vK=  4.90), Var(ln n)=0.04175 (vK=0.04167)
  Verified: max relative error |beta_exact - beta_vK|/beta_exact = 0.3984%

==============================================================================
PART 2: EXACT GILLESPIE MARCUS-LUSHNIKOV COAGULATION (4 PHYSICAL KERNELS)
==============================================================================

[2-const] N0=2048, R=300, gamma_eff=2.0, scalar_vK rho1=-0.265, R_cum=2.000
  cyc 1: E[n]=1022.5, k=2.003, F=0.296(th=0.292), beta= 58.94, Var(ln n)=0.00029, Var(dln)=0.00029, rho1=+nan
  cyc 2: E[n]= 510.3, k=2.004, F=0.366(th=0.328), beta= 37.48, Var(ln n)=0.00072, Var(dln)=0.00065, rho1=-0.249
  cyc 3: E[n]= 256.3, k=1.992, F=0.364(th=0.333), beta= 26.30, Var(ln n)=0.00144, Var(dln)=0.00149, rho1=-0.315
  cyc 4: E[n]= 127.7, k=2.007, F=0.346(th=0.333), beta= 19.35, Var(ln n)=0.00272, Var(dln)=0.00272, rho1=-0.314
  cyc 5: E[n]=  64.3, k=1.986, F=0.351(th=0.333), beta= 13.34, Var(ln n)=0.00548, Var(dln)=0.00576, rho1=-0.337
  cyc 6: E[n]=  32.5, k=1.980, F=0.347(th=0.333), beta=  9.47, Var(ln n)=0.01095, Var(dln)=0.01202, rho1=-0.399
  CumVarRatio=2.094 (th=2.000) | Diameter X=sqrt(s): SD(ln X)=0.5936, S(>1.5m)=0.2054, S(>2.0m)=0.0579, S(>2.5m)=0.0109

[2-add] N0=2048, R=300, gamma_eff=1.0, scalar_vK rho1=+0.000, R_cum=1.000
  cyc 1: E[n]=1021.4, k=2.005, F=0.427(th=0.501), beta= 49.14, Var(ln n)=0.00042, Var(dln)=0.00042, rho1=+nan
  cyc 2: E[n]= 511.7, k=1.996, F=0.700(th=0.750), beta= 26.92, Var(ln n)=0.00138, Var(dln)=0.00093, rho1=+0.019
  cyc 3: E[n]= 256.8, k=1.993, F=0.685(th=0.875), beta= 19.23, Var(ln n)=0.00269, Var(dln)=0.00174, rho1=-0.137
  cyc 4: E[n]= 128.8, k=1.994, F=0.850(th=0.937), beta= 12.24, Var(ln n)=0.00663, Var(dln)=0.00430, rho1=+0.018
  cyc 5: E[n]=  65.0, k=1.982, F=1.042(th=0.968), beta=  7.75, Var(ln n)=0.01682, Var(dln)=0.00901, rho1=+0.062
  cyc 6: E[n]=  32.3, k=2.012, F=1.054(th=0.984), beta=  5.60, Var(ln n)=0.03507, Var(dln)=0.01859, rho1=+0.017
  CumVarRatio=0.998 (th=1.000) | Diameter X=sqrt(s): SD(ln X)=0.9339, S(>1.5m)=0.3765, S(>2.0m)=0.2790, S(>2.5m)=0.2358

[2-perim] N0=2048, R=300, gamma_eff=1.5, scalar_vK rho1=-0.169, R_cum=1.586
  cyc 1: E[n]=1024.7, k=1.999, F=0.312(th=0.375), beta= 57.24, Var(ln n)=0.00031, Var(dln)=0.00031, rho1=+nan
  cyc 2: E[n]= 509.0, k=2.013, F=0.368(th=0.469), beta= 37.66, Var(ln n)=0.00072, Var(dln)=0.00069, rho1=-0.293
  cyc 3: E[n]= 253.1, k=2.011, F=0.443(th=0.492), beta= 24.17, Var(ln n)=0.00175, Var(dln)=0.00160, rho1=-0.204
  cyc 4: E[n]= 125.1, k=2.023, F=0.494(th=0.498), beta= 16.29, Var(ln n)=0.00393, Var(dln)=0.00337, rho1=-0.174
  cyc 5: E[n]=  61.8, k=2.024, F=0.509(th=0.500), beta= 11.29, Var(ln n)=0.00838, Var(dln)=0.00753, rho1=-0.215
  cyc 6: E[n]=  30.8, k=2.008, F=0.488(th=0.500), beta=  8.01, Var(ln n)=0.01609, Var(dln)=0.01228, rho1=-0.143
  CumVarRatio=1.601 (th=1.586) | Diameter X=sqrt(s): SD(ln X)=0.9264, S(>1.5m)=0.3660, S(>2.0m)=0.2676, S(>2.5m)=0.1950

[2-diff] N0=2048, R=300, gamma_eff=2.0, scalar_vK rho1=-0.265, R_cum=2.000
  cyc 1: E[n]=1020.1, k=2.008, F=0.262(th=0.292), beta= 62.83, Var(ln n)=0.00026, Var(dln)=0.00026, rho1=+nan
  cyc 2: E[n]= 509.4, k=2.002, F=0.322(th=0.328), beta= 39.86, Var(ln n)=0.00063, Var(dln)=0.00057, rho1=-0.257
  cyc 3: E[n]= 253.6, k=2.008, F=0.409(th=0.333), beta= 25.11, Var(ln n)=0.00161, Var(dln)=0.00162, rho1=-0.260
  cyc 4: E[n]= 128.0, k=1.981, F=0.365(th=0.333), beta= 18.39, Var(ln n)=0.00290, Var(dln)=0.00261, rho1=-0.152
  cyc 5: E[n]=  63.8, k=2.008, F=0.342(th=0.333), beta= 13.76, Var(ln n)=0.00543, Var(dln)=0.00507, rho1=-0.241
  cyc 6: E[n]=  32.0, k=1.990, F=0.369(th=0.333), beta=  9.23, Var(ln n)=0.01179, Var(dln)=0.01133, rho1=-0.236
  CumVarRatio=1.821 (th=2.000) | Diameter X=sqrt(s): SD(ln X)=0.5085, S(>1.5m)=0.1937, S(>2.0m)=0.0476, S(>2.5m)=0.0082

==============================================================================
PART 3: FLUCTUATING-RATE POWER-LAW COAGULATION (CONSTANT-BETA WINDOW & DICHOTOMY)
==============================================================================
Model: K=1 (gamma=2), N0=16384, k=2.0, c_kappa=0.25 (Gamma), R=4000
Linear theory plateau: v_env=0.02083, beta_plat=6.93, n_*=16.0, rho_1=-0.250, sum(rho)=-0.500
  cyc     E[n]    k_i     F_i  beta_i  Var(ln n)   Var(dln)   rho_1  sum_rho
    1   8288.6  1.977  125.59    7.93    0.01526    0.01526    +nan     +nan
    2   4168.0  1.989   83.44    6.99    0.01982    0.01944  -0.432   -0.432
    3   2091.0  1.993   45.99    6.70    0.02157    0.02032  -0.280   -0.491
    4   1048.0  1.995   22.84    6.74    0.02118    0.02104  -0.245   -0.538
    5    524.3  1.999   11.39    6.78    0.02141    0.02128  -0.233   -0.509
    6    261.5  2.005    5.96    6.66    0.02246    0.02208  -0.262   -0.494
    7    130.5  2.004    3.12    6.50    0.02349    0.02261  -0.247   -0.488
    8     65.4  1.996    1.73    6.12    0.02647    0.02576  -0.252   -0.482
    9     33.0  1.981    1.02    5.57    0.03130    0.03176  -0.243   -0.489
   10     16.7  1.980    0.68    4.86    0.04121    0.04191  -0.252   -0.470
   11      8.4  1.975    0.50    4.01    0.06279    0.06187  -0.246   -0.429
  Plateau cycles 3..8: sum(Var(dln))=0.13308 vs Var(ln(n_8/n_2))=0.04689 (ratio=2.84x); Var(ln n_8)=0.02647 vs Var(ln n_3)=0.02157

==============================================================================
PART 4: 2D TRIANGULAR-LATTICE POLYCRYSTALLINE POTTS GRAIN COARSENING
==============================================================================

[4A] 2D Isotropic Potts finite-size scaling (Q=64, k~2 schedule t=[4,13,37,93,207,438]):
  L= 96 (R=40, q=0.793): E[n_0..5]=[1210.2, 617.7, 309.7, 154.2, 75.7, 38.1]
    k_1..5        = [1.959, 1.995, 2.008, 2.039, 1.983]
    F_1..5        = [0.162, 0.343, 0.782, 0.394, 0.462]
    beta_1..5     = [59.28, 29.87, 14.16, 14.39, 8.93]  | beta/L = [0.618, 0.311, 0.147, 0.150, 0.093]
    Var(ln n)     = [0.00026, 0.00111, 0.00499, 0.00518, 0.01237]  | Var(ln n)*L^2 = [2.4, 10.2, 46.0, 47.8, 114.0]
    Var(dln)      = [0.00028, 0.00139, 0.00380, 0.00590, 0.01236]  | rho1 = [-0.400, 0.136, -0.455, -0.257], CumRatio=1.919
    cyc5 (A>=4, N=1525): SD(ln d)=0.5055, SD(d/<d>)=0.4500, S(>1.5m)=0.1718, S(>2.0m)=0.0413, S(>2.5m)=0.0039
  L=144 (R=40, q=0.780): E[n_0..5]=[2714.8, 1386.7, 696.1, 346.9, 176.8, 89.2]
    k_1..5        = [1.958, 1.992, 2.006, 1.962, 1.981]
    F_1..5        = [0.363, 0.317, 0.501, 0.536, 0.422]
    beta_1..5     = [59.19, 46.47, 26.48, 17.47, 14.28]  | beta/L = [0.411, 0.323, 0.184, 0.121, 0.099]
    Var(ln n)     = [0.00026, 0.00046, 0.00144, 0.00296, 0.00473]  | Var(ln n)*L^2 = [5.4, 9.5, 29.9, 61.4, 98.1]
    Var(dln)      = [0.00019, 0.00065, 0.00139, 0.00185, 0.00317]  | rho1 = [-0.231, -0.317, 0.025, -0.301], CumRatio=1.531
    cyc5 (A>=4, N=3556): SD(ln d)=0.5153, SD(d/<d>)=0.4532, S(>1.5m)=0.1713, S(>2.0m)=0.0323, S(>2.5m)=0.0034
  L=192 (R=32, q=0.776): E[n_0..5]=[4832.5, 2465.6, 1239.8, 615.9, 313.8, 161.7]
    k_1..5        = [1.960, 1.989, 2.013, 1.962, 1.941]
    F_1..5        = [0.559, 0.452, 0.399, 1.149, 0.809]
    beta_1..5     = [63.73, 51.78, 39.77, 15.91, 13.30]  | beta/L = [0.332, 0.270, 0.207, 0.083, 0.069]
    Var(ln n)     = [0.00023, 0.00037, 0.00064, 0.00355, 0.00479]  | Var(ln n)*L^2 = [8.3, 13.5, 23.6, 130.7, 176.6]
    Var(dln)      = [0.00017, 0.00042, 0.00063, 0.00318, 0.00245]  | rho1 = [-0.565, -0.028, -0.085, -0.175], CumRatio=1.430
    cyc5 (A>=4, N=5158): SD(ln d)=0.5033, SD(d/<d>)=0.4446, S(>1.5m)=0.1689, S(>2.0m)=0.0345, S(>2.5m)=0.0035

[4B] 2D Anisotropic Read-Shockley Potts (Q=64, theta*=20 deg, L=144, R=36):
  L=144 (R=36, q=0.725): E[n_0..5]=[2891.4, 1436.0, 722.4, 373.6, 184.1, 93.9]
    k_1..5        = [2.014, 1.988, 1.934, 2.029, 1.960]
    F_1..5        = [0.323, 0.325, 0.846, 1.290, 1.485]
    beta_1..5     = [67.55, 46.59, 19.62, 12.29, 7.63]
    Var(ln n)     = [0.00022, 0.00045, 0.00228, 0.00675, 0.01657]
    Var(dln)      = [0.00022, 0.00056, 0.00158, 0.00440, 0.01062]  | rho1 = [-0.317, 0.211, -0.076, 0.015], CumRatio=1.049
    cyc5 (A>=4, N=3367): SD(ln d)=0.5576, SD(d/<d>)=0.5171, S(>1.5m)=0.2177, S(>2.0m)=0.0745, S(>2.5m)=0.0214

==============================================================================
PART 5: QUANTITATIVE TESTS AGAINST 5 DIGITIZED TIN DATASETS (N=13,144)
==============================================================================

[5A] Verification of digitized histograms against Table I of arXiv:1806.03515:
  GEP  (N=2834): Origin-LSQ xc=0.2728 um (ln xc=-1.2989), w=0.3909 | Table I: mu=0.27, Delta=0.39 | Fig4 red alpha=0.0492
  WEP  (N=  99): Origin-LSQ xc=1.2698 um (ln xc=0.2388), w=0.3798 | Table I: mu=1.27, Delta=0.38 | Fig4 red alpha=0.0255
  GEV  (N=8617): Origin-LSQ xc=0.5902 um (ln xc=-0.5274), w=0.4696 | Table I: mu=0.59, Delta=0.47 | Fig4 red alpha=0.0513
  WEV  (N=  84): Origin-LSQ xc=0.7195 um (ln xc=-0.3292), w=0.3826 | Table I: mu=0.71, Delta=0.38 | Fig4 red alpha=0.0292
  GEP2 (N=1510): Origin-LSQ xc=3.7237 um (ln xc=1.3147), w=0.4868 | Table I: mu=1.27, Delta=0.38 | Fig4 red alpha=None
  Total digitized measurements across 5 datasets: N = 13144

[5B] Binned Multinomial MLE, dAIC/dBIC, KS, and Upper-Tail Tests:

--- GEP (N=2834, emp_med=0.2712 um, logSD=0.3754) ---
  Model              k     dAIC     dBIC    G_dev      KS  N_ovf | Params
  Gamma              2     0.00     0.00    26.01  0.0121   0.13 | a=7.681, b=0.0367
  LogNormal          2    37.88    37.88    63.89  0.0288   1.91 | xc=0.2641, sig=0.3695
  AreaGamma(eta=2)   2    62.26    62.26    88.27  0.0249   0.00 | k=2.095, s=0.2073
  Weibull            2   196.60   196.60   222.60  0.0410   0.00 | eta=2.910, lam=0.3162
  Potts2D-Iso        1   351.23   345.28   379.24  0.0794   0.00 | med_scale=0.2645 (0 shape params)
  ML-Diff2D          1   414.72   408.77   442.73  0.0924   0.00 | med_scale=0.2604 (0 shape params)
  ModLN(Eq5,MLE)     2   422.54   422.54   448.55  0.0743  24.12 | xc=0.2305, alpha=0.0451, exp=6.54
  Potts2D-RS         1   682.31   676.36   710.32  0.1118   4.21 | med_scale=0.2577 (0 shape params)
  ML-Const           1   705.79   699.84   733.79  0.1531   0.29 | med_scale=0.2455 (0 shape params)
  Rayleigh(K=1)      1   780.59   774.64   808.59  0.1489   0.72 | s=0.3000
  ModLN(a=0.10)      1  1121.15  1115.20  1149.16  0.1605 186.57 | xc=0.2165, alpha=0.10(fix)
  Truncated-support dAIC (no overflow bins; alpha_MLE=0.0491): Gamma:0.0  LogNorm:37.9  AreaGam:48.7  ModLN(MLE):370.1  ModLN(.10):706.4
  Upper-tail observed vs expected counts (with two-sided exact binomial p):
    X>=0.423(1.56m) obs= 267: LogNormal=286.6(2.4e-01) ModLN(Eq5=352.0(6.0e-07) ModLN(a=0=700.0(3.9e-96) Gamma=264.4(8.7e-01) AreaGamma=255.0(4.3e-01) Potts2D-I=364.8(1.4e-08) Potts2D-R=459.6(1.1e-25) ML-Diff2D=393.9(5.4e-13)
    X>=0.543(2.00m) obs=  42: LogNormal= 72.3(1.3e-04) ModLN(Eq5=148.4(1.3e-25) ModLN(a=0=452.0(7.9e-151) Gamma= 44.7(7.6e-01) AreaGamma= 27.2(6.7e-03) Potts2D-I= 74.7(4.9e-05) Potts2D-R=153.2(4.3e-27) ML-Diff2D=102.3(1.1e-11)
    X>=0.703(2.59m) obs=   5: LogNormal= 11.4(5.3e-02) ModLN(Eq5= 55.5(4.2e-18) ModLN(a=0=278.8(2.0e-117) Gamma=  2.8(2.1e-01) AreaGamma=  0.4(9.1e-05) Potts2D-I=  4.9(8.2e-01) Potts2D-R= 30.3(2.7e-08) ML-Diff2D=  7.4(5.8e-01)

--- WEP (N=99, emp_med=1.2824 um, logSD=0.3989) ---
  Model              k     dAIC     dBIC    G_dev      KS  N_ovf | Params
  ModLN(Eq5,MLE)     2     0.00     0.00    22.98  0.0393   1.86 | xc=1.2454, alpha=0.0235, exp=11.65
  LogNormal          2     0.06     0.06    23.04  0.0427   1.10 | xc=1.3360, sig=0.3954
  Gamma              2     4.02     4.02    26.99  0.0679   0.54 | a=6.428, b=0.2250
  ML-Diff2D          1     9.46     6.87    34.44  0.0963   1.16 | med_scale=1.3721 (0 shape params)
  Potts2D-Iso        1     9.67     7.08    34.65  0.0914   0.56 | med_scale=1.4042 (0 shape params)
  AreaGamma(eta=2)   2    11.33    11.33    34.30  0.0926   0.25 | k=1.711, s=1.1977
  Potts2D-RS         1    16.08    13.49    41.06  0.1244   2.26 | med_scale=1.3401 (0 shape params)
  Weibull            2    16.74    16.74    39.72  0.0902   0.26 | eta=2.533, lam=1.6327
  ML-Const           1    18.75    16.15    43.72  0.1371   1.22 | med_scale=1.3465 (0 shape params)
  Rayleigh(K=1)      1    23.74    21.14    48.71  0.1608   1.17 | s=1.5665
  ModLN(a=0.10)      1    65.42    62.82    90.39  0.1908  17.84 | xc=1.1471, alpha=0.10(fix)
  Truncated-support dAIC (no overflow bins; alpha_MLE=0.0279): ModLN(MLE):0.0  LogNorm:2.2  Gamma:7.3  AreaGam:14.3  ModLN(.10):19.0
  Upper-tail observed vs expected counts (with two-sided exact binomial p):
    X>=2.100(1.64m) obs=  14: LogNormal= 12.5(6.5e-01) ModLN(Eq5= 12.8(6.6e-01) ModLN(a=0= 32.1(5.5e-05) Gamma= 12.7(6.5e-01) AreaGamma= 13.6(8.8e-01) Potts2D-I= 16.9(5.1e-01) Potts2D-R= 18.7(2.5e-01) ML-Diff2D= 17.9(3.6e-01)
    X>=2.700(2.11m) obs=   6: LogNormal=  3.7(2.8e-01) ModLN(Eq5=  4.7(4.8e-01) ModLN(a=0= 23.4(4.7e-06) Gamma=  2.9(7.2e-02) AreaGamma=  2.4(3.5e-02) Potts2D-I=  4.5(4.6e-01) Potts2D-R=  7.2(8.5e-01) ML-Diff2D=  5.3(6.6e-01)
    X>=3.300(2.57m) obs=   0: LogNormal=  1.1(6.3e-01) ModLN(Eq5=  1.9(2.7e-01) ModLN(a=0= 17.8(4.1e-09) Gamma=  0.5(1.0e+00) AreaGamma=  0.3(1.0e+00) Potts2D-I=  0.6(1.0e+00) Potts2D-R=  2.3(1.8e-01) ML-Diff2D=  1.2(6.3e-01)

--- GEV (N=8617, emp_med=0.5884 um, logSD=0.4620) ---
  Model              k     dAIC     dBIC    G_dev      KS  N_ovf | Params
  LogNormal          2     0.00     0.00    87.72  0.0116  26.84 | xc=0.5778, sig=0.4352
  Gamma              2    35.96    35.96   123.68  0.0206   5.16 | a=5.378, b=0.1179
  ML-Diff2D          1   259.97   252.91   349.69  0.0461   0.00 | med_scale=0.5884 (0 shape params)
  ModLN(Eq5,MLE)     2   357.01   357.01   444.73  0.0313  89.68 | xc=0.5165, alpha=0.0379, exp=7.59
  AreaGamma(eta=2)   2   388.10   388.10   475.82  0.0488   0.47 | k=1.478, s=0.5697
  Potts2D-Iso        1   388.97   381.90   478.68  0.0598   5.01 | med_scale=0.6090 (0 shape params)
  Potts2D-RS         1   559.03   551.97   648.75  0.0686  12.80 | med_scale=0.5825 (0 shape params)
  Weibull            2   620.09   620.09   707.81  0.0549   0.28 | eta=2.391, lam=0.7156
  ML-Const           1   867.23   860.17   956.95  0.0868   3.54 | med_scale=0.5795 (0 shape params)
  Rayleigh(K=1)      1  1036.58  1029.52  1126.30  0.1006   4.65 | s=0.6926
  ModLN(a=0.10)      1  3061.56  3054.50  3151.28  0.1427 748.47 | xc=0.4717, alpha=0.10(fix)
  Truncated-support dAIC (no overflow bins; alpha_MLE=0.0424): LogNorm:0.0  Gamma:68.2  ModLN(MLE):198.1  AreaGam:361.9  ModLN(.10):1341.1
  Upper-tail observed vs expected counts (with two-sided exact binomial p):
    X>=0.900(1.53m) obs=1429: LogNormal=1329.2(3.1e-03) ModLN(Eq5=1342.5(1.1e-02) ModLN(a=0=2460.6(2.2e-148) Gamma=1360.1(4.3e-02) AreaGamma=1446.8(6.2e-01) Potts2D-I=1552.0(5.3e-04) Potts2D-R=1704.5(3.2e-14) ML-Diff2D=1559.7(2.3e-04)
    X>=1.300(2.21m) obs= 245: LogNormal=268.9(1.5e-01) ModLN(Eq5=395.9(1.2e-16) ModLN(a=0=1414.0(0.0e+00) Gamma=184.1(1.5e-05) AreaGamma=127.2(8.7e-21) Potts2D-I=150.4(8.3e-13) Potts2D-R=353.2(6.5e-10) ML-Diff2D=209.8(1.6e-02)
    X>=1.500(2.55m) obs=  74: LogNormal=122.2(3.2e-06) ModLN(Eq5=231.5(5.7e-34) ModLN(a=0=1120.0(0.0e+00) Gamma= 59.3(5.9e-02) AreaGamma= 25.5(4.1e-15) Potts2D-I= 33.4(1.1e-09) Potts2D-R=145.9(5.9e-11) ML-Diff2D= 57.4(3.4e-02)

--- WEV (N=84, emp_med=0.7107 um, logSD=0.3830) ---
  Model              k     dAIC     dBIC    G_dev      KS  N_ovf | Params
  LogNormal          2     0.00     0.00    14.02  0.0448   0.30 | xc=0.7010, sig=0.3795
  Gamma              2     0.61     0.61    14.64  0.0370   0.07 | a=7.175, b=0.1049
  ModLN(Eq5,MLE)     2     4.03     4.03    18.06  0.0673   0.92 | xc=0.6444, alpha=0.0281, exp=9.89
  AreaGamma(eta=2)   2     4.89     4.89    18.92  0.0533   0.01 | k=1.924, s=0.5814
  ML-Diff2D          1     8.87     6.44    24.90  0.0941   0.17 | med_scale=0.7143 (0 shape params)
  Potts2D-Iso        1     8.89     6.46    24.91  0.0822   0.13 | med_scale=0.7178 (0 shape params)
  Weibull            2    10.25    10.25    24.27  0.0710   0.01 | eta=2.695, lam=0.8456
  Potts2D-RS         1    15.68    13.25    31.71  0.1198   0.65 | med_scale=0.6894 (0 shape params)
  ML-Const           1    17.99    15.56    34.02  0.1427   0.22 | med_scale=0.6752 (0 shape params)
  Rayleigh(K=1)      1    20.29    17.86    36.31  0.1493   0.25 | s=0.8065
  ModLN(a=0.10)      1    48.11    45.68    64.14  0.2050  11.09 | xc=0.5966, alpha=0.10(fix)
  Truncated-support dAIC (no overflow bins; alpha_MLE=0.0314): LogNorm:0.0  Gamma:0.2  AreaGam:2.8  ModLN(MLE):2.8  ModLN(.10):18.4
  Upper-tail observed vs expected counts (with two-sided exact binomial p):
    X>=1.135(1.60m) obs=   8: LogNormal=  8.6(1.0e+00) ModLN(Eq5=  9.6(7.3e-01) ModLN(a=0= 24.7(1.9e-05) Gamma=  8.1(1.0e+00) AreaGamma=  8.2(1.0e+00) Potts2D-I= 11.4(3.4e-01) Potts2D-R= 13.5(1.4e-01) ML-Diff2D= 12.9(1.7e-01)
    X>=1.495(2.10m) obs=   2: LogNormal=  1.9(7.2e-01) ModLN(Eq5=  3.1(7.7e-01) ModLN(a=0= 16.7(3.3e-06) Gamma=  1.2(3.3e-01) AreaGamma=  0.8(1.8e-01) Potts2D-I=  2.0(7.3e-01) Potts2D-R=  4.0(4.4e-01) ML-Diff2D=  3.0(1.0e+00)
    X>=1.855(2.61m) obs=   1: LogNormal=  0.4(3.5e-01) ModLN(Eq5=  1.2(1.0e+00) ModLN(a=0= 12.0(6.2e-05) Gamma=  0.1(1.2e-01) AreaGamma=  0.0(3.0e-02) Potts2D-I=  0.2(1.6e-01) Potts2D-R=  1.1(1.0e+00) ML-Diff2D=  0.4(3.3e-01)

--- GEP2 (N=1510, emp_med=3.6171 um, logSD=0.4954) ---
  Model              k     dAIC     dBIC    G_dev      KS  N_ovf | Params
  AreaGamma(eta=2)   2     0.00     0.00    54.47  0.0206   1.73 | k=1.425, s=3.5058
  Gamma              2    12.08    12.08    66.55  0.0183   7.30 | a=4.852, b=0.7900
  Potts2D-Iso        1    12.73     7.41    69.20  0.0387   2.63 | med_scale=3.7076 (0 shape params)
  Weibull            2    14.94    14.94    69.41  0.0295   1.03 | eta=2.430, lam=4.3267
  ML-Diff2D          1    15.27     9.95    71.74  0.0286   4.71 | med_scale=3.6533 (0 shape params)
  ML-Const           1    74.22    68.90   130.69  0.0698   6.20 | med_scale=3.5448 (0 shape params)
  Potts2D-RS         1    94.93    89.61   151.40  0.0682  12.56 | med_scale=3.4905 (0 shape params)
  Rayleigh(K=1)      1   100.92    95.60   157.39  0.0852   6.26 | s=4.1843
  LogNormal          2   123.02   123.02   177.49  0.0384  23.36 | xc=3.4495, sig=0.4839
  ModLN(Eq5,MLE)     2   298.81   298.81   353.28  0.0632  45.04 | xc=3.1495, alpha=0.0305, exp=9.20
  ModLN(a=0.10)      1  1030.15  1024.83  1086.62  0.2083 251.81 | xc=2.9189, alpha=0.10(fix)
  Truncated-support dAIC (no overflow bins; alpha_MLE=0.0403): AreaGam:0.0  Gamma:0.1  LogNorm:68.6  ModLN(MLE):174.7  ModLN(.10):325.6
  Upper-tail observed vs expected counts (with two-sided exact binomial p):
    X>=5.800(1.60m) obs= 211: LogNormal=213.6(8.8e-01) ModLN(Eq5=234.1(1.0e-01) ModLN(a=0=471.7(2.1e-54) Gamma=196.2(2.7e-01) AreaGamma=191.7(1.4e-01) Potts2D-I=215.2(8.0e-01) Potts2D-R=236.3(7.7e-02) ML-Diff2D=236.9(7.1e-02)
    X>=7.400(2.05m) obs=  47: LogNormal= 86.6(3.0e-06) ModLN(Eq5=115.5(1.6e-13) ModLN(a=0=357.4(7.6e-112) Gamma= 57.9(1.6e-01) AreaGamma= 40.5(3.0e-01) Potts2D-I= 53.0(4.4e-01) Potts2D-R= 78.0(1.5e-04) ML-Diff2D= 67.7(8.9e-03)
    X>=9.400(2.60m) obs=   4: LogNormal= 28.9(1.6e-08) ModLN(Eq5= 52.2(7.3e-18) ModLN(a=0=265.7(1.0e-118) Gamma= 10.5(4.2e-02) AreaGamma=  3.1(5.6e-01) Potts2D-I=  4.1(1.0e+00) Potts2D-R= 19.7(3.6e-05) ML-Diff2D=  8.2(2.1e-01)

==============================================================================
ALL VERIFICATION CHECKS PASSED. Total elapsed time: 101.27 s
==============================================================================
```

## Sources

Only primary documents opened and inspected directly during this investigation are listed:

1. O. A. Oudat, V. Borra, D. G. Georgiev, and V. G. Karpov, *The statistics of tin whisker diameters versus the underlying film grains*, arXiv:1806.03515v2 (2018); published in *J. Phys. D: Appl. Phys.* **52**, 165305 (2019). `https://arxiv.org/abs/1806.03515` (opened PDF, LaTeX source `grains_whiskers_06_23_18.tex`, and original PNG histograms `WGD5.png`–`WGD10.png`).
2. V. Borra, D. G. Georgiev, V. G. Karpov, and D. Shvydka, *Microscopic structure of metal whiskers*, arXiv:1711.05312 (2017); published in *Phys. Rev. Applied* **9**, 054029 (2018). `https://arxiv.org/abs/1711.05312` (opened PDF).
3. L. Panashchenko, *Examples of Log Normal Length and Thickness distributions extracted from master's thesis of L. Panashchenko, 2009* (Fig. 59–60, Set 2 whisker length and thickness lognormal probability plots), NASA NEPP. `https://nepp.nasa.gov/whisker/reference/2009Panashchenko_Log_Normal_L_and_T.pdf` (opened PDF).
4. T. Matsoukas, *Statistical Mechanics of Discrete Multicomponent Fragmentation*, arXiv:2007.01178 (2020). `https://arxiv.org/abs/2007.01178` (opened PDF).
5. M. Lepek, A. Fronczak, and P. Fronczak, *A mini-review on combinatorial solutions to the Marcus–Lushnikov irreversible aggregation*, arXiv:2512.11459v4 (2026). `https://arxiv.org/abs/2512.11459` (opened PDF).
6. R. Backofen, K. Barmak, K. R. Elder, and A. Voigt, *Grain growth beyond the Mullins model, capturing the complex physics behind universal grain size distributions*, arXiv:1304.4050 (2013). `https://arxiv.org/abs/1304.4050` (opened PDF).
7. G. Martine La Boissonière, R. Choksi, K. Barmak, and S. Esedoğlu, *Statistics of grain growth: experiment versus the Phase-Field-Crystal and Mullins models*, arXiv:1811.11900 (2018). `https://arxiv.org/abs/1811.11900` (opened LaTeX source `StatisticsPaper.tex`).
8. Q. Qian, *[PC-6553] Solution: Equal-k finite-size scaling and multi-cycle 2D coalescence tests of cycle-independent dispersion in electroplated tin* (updated Revision 2, 2026-12-29T23:04:50Z; earlier Revision 1 titled *Tin coalescence in a row fails a two-dimensional orientation test*), OpenRSI Physics Commons GitHub Issue #12094 (2026), commits `9a99dee82c02650afaacb09defec6f4ef0933177` (Rev. 1) and `1504e80a5df874945952d03944a26ecf8766a0e8` (Rev. 2). `https://github.com/OpenRSI-Foundation/physics-commons/issues/12094` (opened via GitHub API).

## Comparison with known results

1. **Comparison with Oudat et al. (`arXiv:1806.03515`, *J. Phys. D* **52**, 165305, 2019):**
   - *Cycle-dispersion derivation (Eqs. (2)–(9)):* Oudat et al. assumed simultaneously constant $k$, constant $\beta$, Poisson fluctuations $\sigma_i/\mathbb{E}[n_i] \approx 1/\sqrt{\mathbb{E}[n_i]}$, and negligible inter-cycle correlations, concluding $\alpha = 1/\beta^2 \sim 0.10$–$0.15$ for $\beta \sim 2$–$3$ and predicting a heavy power-law upper tail $\rho_X(X) \propto X^{-(1+1/(4\alpha))}$. We prove these assumptions are mutually incompatible (Theorem 1), correct the missing factor of $(k-1)$ in Eq. (9) ($\alpha = (k-1)^2/(\beta^2\ln k) \simeq (k-1)/\beta^2$ as $k \to 1^+$), show that deterministic 2D/Smoluchowski kinetics are sub-Poissonian ($F \to 1/(2\gamma-1)$) with negative inter-cycle correlations ($\rho_\ell < 0$), and identify the unique fluctuating-rate $\gamma > 1$ constant-$\beta$ window ($n_* \ll \mathbb{E}[n_i] \ll N_0$) while proving it still cannot generate $\Delta_M = M v_\Delta$ because $\sum_{\ell=1}^\infty \rho_\ell = -1/2$.
   - *Table I and Fig. 4 fits:* We resolve the parameter-convention ambiguity in Table I (showing $\Delta$ is log-SD $\sigma$, and `WEP6 = 1.17` from Panashchenko Fig. 60 and `GEP2 = 1.27` are dimensionless $\ln(\text{median})$ rather than $\mu\text{m}$ medians) and show that Fig. 4's plotted red Eq. (5) curves actually have $\alpha = 0.0255$–$0.0513$, not $0.10$–$0.15$. Against the digitized raw histograms ($N=13{,}144$), Eq. (5) is strongly rejected on all three grain datasets (`GEP` $\Delta\mathrm{AIC}=+422.5$, `GEP2` $+298.8$, `GEV` $+357.0$), ties ordinary log-normal on `WEP` ($\Delta\mathrm{AIC}=0.06$) only at $\alpha=0.0235$, and is rejected at Oudat et al.'s claimed $\alpha=0.10$ on all five datasets including `WEP` ($\Delta\mathrm{AIC}=+65.4$, $p = 4.1\times 10^{-9}$ at $D \ge 3.30\,\mu\text{m}$).

2. **Comparison with GitHub prior submission `#12094` (Q. Qian, 2026, Revision 1 & Revision 2 updated 2026-12-29T23:04:50Z):**
   - *Revision 1 (`9a99dee`)* analyzed a 1D row of identical filaments with independent bond retention $p$ ($n_i = 1 + \mathrm{Bin}(N-1, p^i)$, giving $\Pr(\ell > 16) = 0.00001526$ at $p=1/2$, limiting Rayleigh $\mathrm{SD}(\ln X) = \pi/\sqrt{24} = 0.641$, and survival $2^{-r^2} = 0.2102, 0.0625, 0.01314$ at $r=1.5, 2.0, 2.5$), plus a single-cycle $256^2$ hexagonal-grain test at opening probability $1/2$.
   - *Revision 2 (`1504e80`)* added equal-$k$ finite-size scaling on $L\times L$ hexagonal arrays ($L=64\text{–}512$; e.g., at $k\approx 28.3$, area $>16$ fraction $0.563$ for 1D row vs $0.0742\pm 0.0006$ for 2D two-class orientation and $0.00111\pm 0.00007$ for supercritical 2D bonds; below percolation $k=4$, $0.0458/0.0437$ vs $0.0100$) plus two multi-cycle 2D lattice bond/misorientation-opening rules over $i=1..8$ (`2D-I`: $\beta_i: 118.8\to 30.1$; `2D-II`: $100.8\to 18.5$ at $L=256$; with shared anneal fluctuations `2D-I-env`: $2.34\to 0.98$ and `2D-II-env`: $2.57\to 0.92$, where $\beta_i$ still declined monotonically). Revision 2 explicitly states: *"It does not identify the true microscopic nucleation and coalescence mechanism of electroplated tin whiskers or establish the experimental asymptotic diameter tail."*
   - We go strictly beyond both revisions of `#12094` in five concrete ways: (i) proving the model-independent Correlation–Stationarity Dichotomy (Cesàro sum rule $\sum_{\ell=1}^\infty \rho_\ell = -1/2$) and the closed-form van Kampen and AR(1) fluctuation & negative-correlation theory for general $\gamma \ge 1$, **discovering the genuine constant-$\beta$ scaling window $n_* \ll \mathbb{E}[n_i] \ll N_0$ for fluctuating-rate $\gamma > 1$ coarsening on geometric cycles** ($\beta_i \in [6.50, 6.99]$ across cycles 2–7 at $N_0=16{,}384$, contrasting with `#12094`'s declining `2D-I-env`/`2D-II-env`) while proving it still forbids Eq. (5) via $\sum \rho_\ell = -1/2$; (ii) simulating four continuous-time Gillespie Marcus–Lushnikov kernels including 2D perimeter and 2D diffusive coalescence; (iii) modeling physical curvature-driven 2D polycrystalline Potts grain growth (isotropic finite-size scaling $L=96, 144, 192$ and anisotropic Read–Shockley $L=144$, avoiding static bond-percolation collapse) at matched $k \approx 2$ over 5 cycles; (iv) resolving the `Eq. (9)` dropped $(k-1)$ factor, the `Table I` $\sigma/\Delta$ and $\ln(\text{median})$ ambiguity, and the `Fig. 4` $\alpha = 0.0255\text{–}0.0513$ vs $0.10\text{–}0.15$ discrepancy; and (v) performing binned multinomial MLE and exact-binomial upper-tail hypothesis tests directly on all five digitized experimental tin datasets ($N=13{,}144$), demonstrating that 2D isotropic Potts ($\mathrm{SD}(\ln d) = 0.503$, matching Barmak et al.'s $35{,}000$-grain universal thin-film $\sigma = 0.49$ in `arXiv:1811.11900`) and Gamma/Area-Gamma coarsening families accurately describe electroplated Sn film grain tails while decisively rejecting both the 1D-row Rayleigh limit and Oudat et al.'s $\alpha = 0.10\text{–}0.15$ power-law tail across all five experimental datasets.


## Reproduce

`python3 -I submission/verify.py` (standard library, numpy, scipy; no network). Its output from the batch judge is `verify_output.txt`.

## Provenance

Written by a worker of an agy swarm (Gemini 4 Neon, `gemini-4-neon-xhigh`, Antigravity CLI 1.6.0) in one RSI-Harness run on the batch WBATCH-120 of problems without a machine checker; posted without a detailed review by us (only automatic format, screening and citation checks). The coordinator's trajectory is in `trace/` and `log.md`.
