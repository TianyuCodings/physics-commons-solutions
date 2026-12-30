## Result

We establish three theorems and one heuristic PSV diagnostic on the 0–156.905 Ma **Ogg (2020) GPTS2020** record (299 chrons, 297 interior, 298 reversals, $\bar\lambda=1.8992$/Myr, 37.314 Myr CNS `C34n`; cross-checked on `CK95`/`GTS12`):

1. **Exact Distribution-Free Rejection of Continuous Stationary Renewals (Theorem 1, extending Naidu 1975):** Although a stationary lognormal passes marginal KS ($p=0.7716$ incl. CNS; $0.9685$ excl. CNS), exact rank-exchangeability permutations ($B=50{,}000$, floor $2.00\times 10^{-5}$) reject **every** continuous stationary renewal—incl. lognormal, Pareto/Lomax, Truncated Lévy, and 1D bistable Fokker–Planck models—at exact distribution-free **$p_{\text{perm}}=2.00\times 10^{-5}$** ($Q(10)=101.13$, $r_1=+0.2796$, CUSUM $=2.315$; asymp. $\chi^2_{10}$ reference $3.24\times 10^{-17}$, not distribution-free). Rejection holds without CNS ($Q(10)=95.48$, $p_{\text{perm}}=2.00\times 10^{-5}$, $p_{\text{asy}}=4.35\times 10^{-16}$), separately on C-seq ($\rho=+0.4156$) and M-seq ($\rho=-0.4266$; CUSUM $2.00\times 10^{-5}$), and on `CK95`/`GTS12`.

2. **Rate-Bounded Cox-Process Bounds (Theorem 2) & Parametric CT-MMPP Fits:** Theorem 2 covers **only stationary ergodic Cox processes** with symmetrized Poincaré time $\tau_P=\gamma_s^{-1}$ (**not** arbitrary MHD dynamos or bistable Fokker–Planck models) and **strictly requires** a ceiling $\lambda_{\text{up}}$ ($\lambda_{\max}$ or $\lambda_{\text{eff}}=\bar\lambda+\sigma_\lambda^2/\bar\lambda$). For $\lambda_{\text{up}}=30\text{–}4$/Myr, the look-elsewhere bound gives **$\tau_P^{\min}=0.300\text{–}2.347$ Myr ($p=0.05$)** ($0.232\text{–}1.835$ Myr, $p=0.01$), excluding $\tau_c=150$ yr and $\tau_d=56$ kyr ($P_{\text{LE}}\le 5.18\times 10^{-10}$ at 30/Myr). Without a ceiling sub-Myr exclusion fails: a 2-state Cox chain ($\lambda\in\{0,10^4\}$/Myr, $\tau_P=56$ kyr) gives exact survival $0.8812$ over 37.314 Myr (bound $0.8813$). Separately, BIC-optimal reversible $K=3$ CT-MMPP ($\hat\tau_P=31.27$ Myr) yields a **model-specific** 95% profile-LRT bound **$\tau_P\ge 10.47$ Myr** ($K=2$ C-seq: $\ge 3.84$ Myr).

3. **Renewal NBU/NWU Sign Law for Carbone et al. (2006)'s $H$-Test & Hawkes Counterexample (Theorem 3):** For **independent (renewal) intervals only**, non-exponential NWU renewals satisfy $\mathbb{E}[H]<1/2$ and NBU renewals satisfy $\mathbb{E}[H]>1/2$. **Theorem 3 does not cover dependent intervals:** a clustered linear Hawkes process ($\mu=1$, $\alpha=0.3$, $\mathrm{Gamma}(10,\text{mean }0.3)$ delay; $F(\infty)=2.041>1$, $\text{CV}=1.266$) yields **$\mathbb{E}[H]=0.5119\pm 0.0004>1/2$** (shuffling drops it to $0.4914<1/2$). We withdraw claims that Hawkes processes generally give $\mathbb{E}[H]<1/2$ or that $H$ eliminates short-range Hawkes/Lévy clustering. Smooth-NHPP rescaling on GPTS2020/CK95 gives underdispersed residuals ($\text{CV}=0.751\text{–}0.981$, Gamma $k=1.293\text{–}1.615>1$, $r_1\ p\ge 0.072$); 23–35 kyr dead time reproduces $\bar H$ and KS $D$ ($p=0.14\text{–}0.56$).

4. **Heuristic PSV Diagnostic & CMB Flux Scaling:** Spherical harmonics show Lhuillier et al. (2025)'s $S_B$ (post-CNS elasticity $-0.0067$, 95% CI $[-0.1055,+0.0920]$) does not scale proportionally with reduced proxies ($\sigma_\theta,S_V,R_{\text{ND,CMB}}$); **no $>95\%$ exclusion** is claimed. Pétrélis et al. (2009)'s $\sim 3\times$ contrast ($\Delta$ vs. $\epsilon$) is heuristic alongside Olson & Amit (2015) flux ratios ($q_s/q_p=0.725$, Jurassic $1.150\text{–}1.219$).

## Claim

partial result

## Which open part

PC-809 asks (A) whether reversal-rate changes and superchrons arise spontaneously in a stationary MHD dynamo, and (B) if mantle forcing is needed, which CMB/core control ($Q_{\text{CMB}}$, heterogeneity, or SSL) governs them.

- **What this contribution establishes:**
  1. **Theorem 1:** Rejects all continuous stationary renewals (incl. heavy-tailed and 1D bistable Fokker–Planck models) on GPTS2020 (with/without CNS) at exact distribution-free $p_{\text{perm}}=2.00\times 10^{-5}$ ($B=50{,}000$; asymp. $\chi^2_{10}$ $3.24\times 10^{-17}$/$4.35\times 10^{-16}$), extending Naidu (1975).
  2. **Theorem 2 & CT-MMPP:** For **rate-bounded Cox processes only**, proves $\tau_P^{\min}=0.300\text{–}2.347$ Myr ($p=0.05$) for $\lambda_{\text{up}}=30\text{–}4$/Myr, shows ceiling necessity ($\tau_P=56$ kyr gives $P=0.8812$), and fits a parametric $K=3$ CT-MMPP ($\tau_P\ge 10.47$ Myr, 95% CL).
  3. **Theorem 3:** Proves NBU/NWU sign inversion of Carbone et al. (2006)'s $H$-test for **independent intervals only**; a delayed-Gamma Hawkes counterexample gives $\mathbb{E}[H]\approx 0.512>1/2$ (so $H$ does not rule out Hawkes/Lévy clustering); a refractory NHPP (23–35 kyr) fits GPTS2020/CK95.
  4. **PSV heuristic:** Reduced proxies cannot exclude ($>95\%$) noise/convective forcing from $S_B$; Pétrélis et al. (2009)'s $\sim 3\times$ contrast is heuristic.

- **Open:** Non-Cox MHD intermittency, $\gtrsim 10$ Myr modes, and synthetic-$S_B$ tests of $Q_{\text{CMB}}$, heterogeneity, and SSL.

## Derivation

### 1. Proof of Theorem 1 (Exact Distribution-Free Rejection of All Continuous Stationary Renewals)

Let $0 = t_0 < t_1 < \dots < t_{298} < t_{299} = T_{\text{obs}} = 156.905\text{ Ma}$ be the chron boundaries of the unbroken GPTS2020 seafloor-anomaly sequence (`C1n` through `M29n.2n`), and let $\Delta t_j = t_j - t_{j-1}$ ($j = 1, \dots, 299$) be the chron durations. The first chron (`C1n`, $0\text{–}0.773\text{ Ma}$) is right-censored at the present and the last chron (`M29n.2n`) is truncated at the end of the continuous seafloor sequence; the remaining $n = 297$ interior chrons $\Delta t_2, \dots, \Delta t_{298}$ are complete, uncensored inter-reversal waiting times.

Under **any** stationary renewal process with arbitrary continuous inter-event distribution $F$ on $(0, \infty)$—including Exponential, Gamma, Weibull, Lognormal, Pareto/Lomax, Truncated Lévy, and the asymptotically exponential barrier-crossing intervals of stationary 1D bistable Fokker–Planck models (Meduri & Wicht 2016; Pétrélis et al. 2009)—the complete interior durations $(\Delta t_2, \dots, \Delta t_{298})$ are strictly i.i.d. draws from $F$. Consequently, their rank vector $R = (R_1, \dots, R_n)$ (and standardized ranks $z_i = (R_i - \bar R)/s_R$, where $s_R = \sqrt{\frac{1}{n}\sum_i (R_i - \bar R)^2}$) is **exactly exchangeable** under the symmetric group $S_n$: all $n!$ permutations have identical probability $1/n!$, completely independent of $F$ (requiring no finite-variance assumption, unlike the linear raw-interval autocorrelation studied by Naidu 1975). For any order-sensitive test statistic $T(z)$—specifically:
1. Lag-1 rank autocorrelation $r_1 = \frac{1}{n}\sum_{i=1}^{n-1} z_i z_{i+1}$,
2. Rank Ljung–Box portmanteau statistic $Q(m) = n(n+2)\sum_{k=1}^m \frac{r_k^2}{n-k}$ ($m = 10$),
3. Standardized rank CUSUM $C = \frac{1}{\sqrt{n}}\max_{1 \le k \le n}\left|\sum_{i=1}^k z_i\right|$,
4. Monotonic Spearman trend $\rho = \mathrm{corr}(i, R_i)$,

the Monte Carlo permutation $p$-value
$$p_{\text{perm}} = \frac{1 + \#\{\pi_b : T(z_{\pi_b}) \ge T(z_{\text{obs}})\}}{B + 1}$$
(two-sided $|T|$ for $r_1$ and $\rho$) over $B$ i.i.d. uniform permutations $\pi_b \in S_n$ is **strictly finite-sample exact and distribution-free**: $\mathbb{P}_{H_0}(p_{\text{perm}} \le \alpha) \le \alpha$ for every $\alpha \in (0, 1)$ and every continuous law $F$. By contrast, the classical $\chi^2_{10}$ tail probability $p_{\text{asy}} = \mathbb{P}(\chi^2_{10} \ge Q(10))$ (and the Student-$t$ approximation for $\rho$) are **asymptotic large-$n$ approximations**, not finite-sample distribution-free $p$-values; we report both explicitly and keep them strictly separated in Section Verification.

---

### 2. Proof of Theorem 2 (Exact Non-Asymptotic Dirichlet-Form / Feynman–Kac Bounds for Rate-Bounded Stationary Ergodic Cox Processes)

**Explicit Model Class & Assumptions:** Let $(X_t)_{t \ge 0}$ be a stationary ergodic Markov process on a measurable state space $(\mathcal{S}, \mathcal{F})$ with invariant probability measure $\pi$, $L^2(\pi)$ semigroup $(P_t)_{t \ge 0}$, generator $\mathcal{L}$ on domain $\mathcal{D}(\mathcal{L})$, and Dirichlet form
$$\mathcal{E}(f, f) := \langle f, -\mathcal{L}f \rangle_\pi = \langle f, -\mathcal{L}_s f \rangle_\pi \ge 0, \qquad \mathcal{L}_s := \tfrac{1}{2}(\mathcal{L} + \mathcal{L}^*),$$
where $\mathcal{L}^*$ is the $L^2(\pi)$-adjoint. Assume $(X_t)$ satisfies a Poincaré inequality with optimal symmetrized spectral gap (Poincaré constant)
$$\gamma_s := \inf_{\substack{f \in \mathcal{D}(\mathcal{L}) \\ \mathrm{Var}_\pi(f) > 0}} \frac{\mathcal{E}(f, f)}{\mathrm{Var}_\pi(f)} > 0, \qquad \tau_P := \gamma_s^{-1}.$$
*Remark on reversibility:* When $(X_t)$ is reversible ($\mathcal{L} = \mathcal{L}^*$), $\gamma_s$ equals the exact $L^2(\pi)$ spectral gap $\gamma$. When $(X_t)$ is non-reversible, $\gamma_s \le \inf\{\mathrm{Re}(\zeta) : \zeta \in \sigma(-\mathcal{L}|_{L^2_0(\pi)})\} =: \mathrm{Re}(\gamma)$ is the spectral gap of the symmetrized generator $\mathcal{L}_s$; degenerate-noise deterministic limit cycles can satisfy $\gamma_s = 0$ ($\tau_P = \infty$) even when $\mathrm{Re}(\gamma) > 0$.

Assume reversals form a **doubly stochastic Poisson (Cox) process** $N$ with conditional intensity $\lambda(X_t) \ge 0$, marginal law $\nu = \pi \circ \lambda^{-1}$, mean $\bar\lambda = \mathbb{E}_\pi[\lambda] > 0$, and variance $\sigma_\lambda^2 = \mathrm{Var}_\pi(\lambda)$.

*Remark on model scope (what Theorem 2 does NOT cover):* Theorem 2 applies only to the Cox / Markov-modulated Poisson process class above. In particular:
1. A **bistable Fokker–Planck / Langevin model** (e.g., Meduri & Wicht 2016; Pétrélis et al. 2009) whose reversals are **barrier-crossing first-passage events** of the dipole state itself is **not** a Cox process covered by Theorem 2 (stationary 1D bistable Fokker–Planck reversals are asymptotically i.i.d. exponential renewal events, governed instead by Theorem 1).
2. Arbitrary high-dimensional stationary nonlinear MHD dynamos whose reversal point process is not a Cox process are not directly covered by Theorem 2.
3. Parts (i)–(ii) below **strictly require** an assumed upper bound $\lambda_{\text{up}}$ (either $\lambda_{\max}$ in Corollary 2A or $\lambda_{\text{eff}} := \bar\lambda + \sigma_\lambda^2/\bar\lambda$ in Corollary 2B); without such a ceiling, $\mu_{\min} \to 0$ as $\lambda_{\text{up}} \to \infty$ and no non-trivial lower bound on $\tau_P$ exists.

#### Part (i): Superchron Survival Decay Bound (Reversible or Non-Reversible Cox Processes)
Define the Feynman–Kac semigroup $(Q_t f)(x) := \mathbb{E}_x\!\left[f(X_t)\exp\!\left(-\int_0^t \lambda(X_s)\,ds\right)\right]$ with generator $\mathcal{L} - \lambda$. For any real-valued $f \in \mathcal{D}(\mathcal{L})$:
$$\frac{d}{dt}\|Q_t f\|_2^2 = 2\langle Q_t f, (\mathcal{L} - \lambda) Q_t f \rangle_\pi = -2\Big(\mathcal{E}(Q_t f, Q_t f) + \langle Q_t f, \lambda Q_t f \rangle_\pi\Big).$$
Because the antisymmetric part $\frac{1}{2}(\mathcal{L} - \mathcal{L}^*)$ drops out identically from the real inner product $\langle g, \mathcal{L} g\rangle_\pi$, no reversibility assumption is needed. Applying the Poincaré inequality $\mathcal{E}(g, g) \ge \gamma_s(\|g\|_2^2 - \langle g, \mathbf{1}\rangle_\pi^2)$ gives
$$\frac{d}{dt}\|Q_t f\|_2^2 \le -2\,\mu_*(\gamma_s, \nu)\,\|Q_t f\|_2^2,$$
where
$$\mu_*(\gamma_s, \nu) := \inf_{\|g\|_2 = 1}\left\{\int_{\mathcal{S}} (\lambda + \gamma_s) g^2\,d\pi - \gamma_s\left(\int_{\mathcal{S}} g\,d\pi\right)^2\right\}.$$
By Grönwall's inequality with $f = \mathbf{1}$ ($\|\mathbf{1}\|_2 = 1$) and Cauchy–Schwarz:
$$\mathbb{P}_\pi\big(N([0, L]) = 0\big) = \mathbb{E}_\pi\!\left[e^{-\int_0^L \lambda(X_s)\,ds}\right] = \langle \mathbf{1}, Q_L \mathbf{1}\rangle_\pi \le \|\mathbf{1}\|_2\|Q_L \mathbf{1}\|_2 \le e^{-\mu_*(\gamma_s, \nu) L}.$$

To evaluate $\mu_*(\gamma_s, \nu)$, take any $\mu < \mathrm{ess\,inf}\,\lambda + \gamma_s$ so that $\lambda + \gamma_s - \mu > 0$ $\pi$-a.s. By Cauchy–Schwarz:
$$\left(\int g\,d\pi\right)^2 = \left(\int \frac{1}{\sqrt{\lambda + \gamma_s - \mu}}\,\sqrt{\lambda + \gamma_s - \mu}\,g\,d\pi\right)^2 \le \left(\int \frac{d\pi}{\lambda + \gamma_s - \mu}\right)\left(\int (\lambda + \gamma_s - \mu) g^2\,d\pi\right).$$
Therefore, whenever $\Phi(\mu) := \mathbb{E}_\nu\!\left[\frac{\gamma_s}{\lambda + \gamma_s - \mu}\right] \le 1$, we obtain $\gamma_s(\int g\,d\pi)^2 \le \int (\lambda + \gamma_s)g^2\,d\pi - \mu\|g\|_2^2$, hence $\mu_*(\gamma_s, \nu) \ge \mu$. (Equality is attained by the rank-1 reset chain $-\mathcal{L}_s = \gamma_s(I - \Pi_0)$ with eigenfunction $g \propto (\lambda + \gamma_s - \mu_*)^{-1}$.)

#### Corollary 2A (Assumed Pointwise Rate Ceiling $\lambda \in [0, \lambda_{\max}]$) and Corollary 2B (Assumed Finite-Variance Ceiling $\lambda_{\text{eff}}$)
- **Corollary 2A:** Assuming $\lambda(x) \in [0, \lambda_{\max}]$ $\pi$-a.s., for fixed $\mu \in (0, \gamma_s)$, $h(\lambda) = \frac{\gamma_s}{\lambda + \gamma_s - \mu}$ is strictly convex on $[0, \lambda_{\max}]$, so $h(\lambda) \le (1 - \lambda/\lambda_{\max})h(0) + (\lambda/\lambda_{\max})h(\lambda_{\max})$. Taking $\mathbb{E}_\nu[\cdot]$ yields
  $$\Phi(\mu) \le \left(1 - \frac{\bar\lambda}{\lambda_{\max}}\right)\frac{\gamma_s}{\gamma_s - \mu} + \frac{\bar\lambda}{\lambda_{\max}}\frac{\gamma_s}{\lambda_{\max} + \gamma_s - \mu} =: \Phi_{\max}(\mu).$$
  For $\lambda_{\max} > \bar\lambda$, $\Phi_{\max}(\mu) = 1$ reduces to the quadratic $\mu^2 - (\gamma_s + \lambda_{\max})\mu + \gamma_s\bar\lambda = 0$, whose unique root in $(0, \gamma_s)$ is
  $$\mu_{\min}(\gamma_s; \bar\lambda, \lambda_{\max}) = \frac{2\gamma_s\bar\lambda}{\gamma_s + \lambda_{\max} + \sqrt{(\gamma_s + \lambda_{\max})^2 - 4\gamma_s\bar\lambda}},$$
  attained with exact equality by the 2-state Bernoulli chain $\lambda \in \{0, \lambda_{\max}\}$ with $p_0 = 1 - \bar\lambda/\lambda_{\max}$ (and for $\lambda_{\max} = \bar\lambda$, $\mu_{\min} = \min(\gamma_s, \bar\lambda) \le \bar\lambda = \mu_*$).

- **Corollary 2B (Unbounded $\lambda \ge 0$ with assumed finite second-moment ceiling $\lambda_{\text{eff}} := \bar\lambda + \sigma_\lambda^2/\bar\lambda = \mathbb{E}_\nu[\lambda^2]/\bar\lambda$):** For any $c := \gamma_s - \mu > 0$, define the quadratic majorant
  $$Q(\lambda) := \frac{1}{c} - \frac{2\lambda_{\text{eff}} + c}{c(\lambda_{\text{eff}} + c)^2}\,\lambda + \frac{1}{c(\lambda_{\text{eff}} + c)^2}\,\lambda^2.$$
  Direct algebraic expansion gives the **exact identity**
  $$Q(\lambda) - \frac{1}{\lambda + c} = \frac{\lambda(\lambda - \lambda_{\text{eff}})^2}{c(\lambda_{\text{eff}} + c)^2(\lambda + c)} \ge 0 \qquad \forall\, \lambda \ge 0.$$
  Taking expectations using $\mathbb{E}_\nu[\lambda] = \bar\lambda$ and $\mathbb{E}_\nu[\lambda^2] = \bar\lambda\,\lambda_{\text{eff}}$ yields $\Phi(\mu) \le \gamma_s\,\mathbb{E}_\nu[Q(\lambda)] = \Phi_{\max}(\mu)\big|_{\lambda_{\max} = \lambda_{\text{eff}}}$, so $\mu_*(\gamma_s, \nu) \ge \mu_{\min}(\gamma_s; \bar\lambda, \lambda_{\text{eff}})$ holds for every nonnegative rate distribution with finite second moment, sharply attained by $\{0, \lambda_{\text{eff}}\}$.

#### Necessity of the Rate Ceiling (Sharp Unbounded-Rate Counterexample)
Observe that at fixed $\gamma_s$ and $\bar\lambda$, $\mu_{\min}(\gamma_s; \bar\lambda, \lambda_{\text{up}}) \sim \frac{\gamma_s\bar\lambda}{\lambda_{\text{up}}} \to 0$ as $\lambda_{\text{up}} \to \infty$. Because Corollary 2A is sharply attained by the 2-state chain $\lambda \in \{0, \lambda_{\text{up}}\}$ with $p_1 = \bar\lambda/\lambda_{\text{up}}$, $q_{01} = \gamma_s p_1$, $q_{10} = \gamma_s(1 - p_1)$, letting $\lambda_{\text{up}}$ become arbitrarily large destroys even sub-Myr exclusion of superchrons: setting $\lambda_{\text{up}} = 10{,}000\text{ Myr}^{-1}$, $\bar\lambda = 1.8992\text{ Myr}^{-1}$, and $\tau_P = \tau_d = 56\text{ kyr}$ ($\gamma_s = 17.857\text{ Myr}^{-1}$) yields $q_{01} = 0.003391\text{ Myr}^{-1}$ (mean quiescent stay $294.86\text{ Myr}$) and $q_{10} = 17.854\text{ Myr}^{-1}$ (mean active burst $56.01\text{ kyr}$ containing $560.1$ reversals on average), giving exact fixed-window survival $\mathbb{P}_\pi(N([0, 37.314\text{ Myr}]) = 0) = 0.8812$ (matching $e^{-\mu_{\min}L_{\text{CNS}}} = 0.8813$). Hence Theorem 2's mixing-time lower bounds are strictly **conditional on an explicit rate ceiling $\lambda_{\text{up}}$**.

#### Part (ii): Exact Non-Asymptotic Look-Elsewhere Superchron Bound
To bound the probability that a reversal-free interval of length $L$ appears *anywhere* inside $[0, T_{\text{obs}}]$ ($T_{\text{obs}} > L$), assume $\mu_{\min} L > 1$ and choose the mesh directly as $\delta := 1/\mu_{\min} \in (0, L)$. Partition $[0, T_{\text{obs}} - L]$ into $M = \lceil (T_{\text{obs}} - L)/\delta \rceil = \lceil \mu_{\min}(T_{\text{obs}} - L) \rceil$ sub-intervals $I_k = [a_k, b_k]$ ($a_k = k\delta$, $b_k = \min((k+1)\delta, T_{\text{obs}} - L)$), each of length $b_k - a_k \le \delta$. For any $t \in I_k$, $a_k \le t \le b_k$, hence $[b_k, a_k + L] \subseteq [t, t + L]$ with length $a_k + L - b_k \ge L - \delta > 0$. Therefore
$$\big\{\exists\, t \in [0, T_{\text{obs}} - L] : N([t, t+L]) = 0\big\} \subseteq \bigcup_{k=0}^{M-1} \big\{N([b_k, a_k + L]) = 0\big\}.$$
By the union bound, stationarity, Part (i), and $\mu_* \ge \mu_{\min}$:
$$\mathbb{P}_\pi\big(\exists\, t \in [0, T_{\text{obs}} - L] : N([t, t+L]) = 0\big) \le M\, e^{-\mu_*(L - \delta)} \le \left\lceil \mu_{\min}(T_{\text{obs}} - L) \right\rceil e^{1 - \mu_{\min} L}.$$

#### Part (iii): Exact Multiscale Fano-Factor Ceiling and Reversible Two-Scale Ratio Bound
Let $g := \lambda - \bar\lambda \in L^2(\pi)$ ($\mathbb{E}_\pi[g] = 0$, $\|g\|_2^2 = \sigma_\lambda^2$). For any stationary Markov process with Poincaré constant $\gamma_s = \tau_P^{-1} > 0$, $\frac{d}{du}\|P_u g\|_2^2 = -2\mathcal{E}(P_u g, P_u g) \le -2\gamma_s\|P_u g\|_2^2$, so $\|P_u g\|_2 \le e^{-\gamma_s u}\|g\|_2$ and $|C_\lambda(u)| = |\langle g, P_u g\rangle_\pi| \le \sigma_\lambda^2 e^{-\gamma_s u}$ for all $u \ge 0$. For a stationary Cox process, the law of total variance gives $\mathrm{Var}(N(W)) = \bar\lambda W + 2\int_0^W (W - u)C_\lambda(u)\,du$, whence
$$F(W) - 1 := \frac{\mathrm{Var}(N(W))}{\mathbb{E}[N(W)]} - 1 \le \frac{2\sigma_\lambda^2}{\bar\lambda}\tau_P\left[1 - \frac{\tau_P}{W}\big(1 - e^{-W/\tau_P}\big)\right] \le 2(\lambda_{\max} - \bar\lambda)\tau_P\left[1 - \frac{\tau_P}{W}\big(1 - e^{-W/\tau_P}\big)\right],$$
using $\sigma_\lambda^2 \le \bar\lambda(\lambda_{\max} - \bar\lambda)$ for $\lambda \in [0, \lambda_{\max}]$.

When $(X_t)$ is **reversible**, spectral decomposition gives $C_\lambda(u) = \int_{[\gamma, \infty)} e^{-su}\,d\mu_g(s)$ with positive spectral measure $\mu_g$, so $F(W) - 1 = \frac{2}{\bar\lambda}\int_{[\gamma, \infty)} s^{-1} h(sW)\,d\mu_g(s)$ where $h(x) := 1 - \frac{1 - e^{-x}}{x} > 0$. The logarithmic elasticity $E_h(x) := \frac{x h'(x)}{h(x)} = \frac{e^x - 1 - x}{(x - 1)e^x + 1}$ satisfies the exact identity
$$E_h'(x) = -\frac{2e^x\big(\cosh x - 1 - \tfrac{1}{2}x^2\big)}{\big((x - 1)e^x + 1\big)^2} < 0 \qquad \forall\, x > 0.$$
Hence for any $W_2 > W_1 > 0$, $\frac{d}{ds}\ln\frac{h(sW_2)}{h(sW_1)} = \frac{1}{s}[E_h(sW_2) - E_h(sW_1)] < 0$, so $\frac{h(sW_2)}{h(sW_1)} \le \frac{h(\gamma W_2)}{h(\gamma W_1)}$ for all $s \ge \gamma$. Integrating against $s^{-1}d\mu_g(s)$ yields the rate-independent **population** two-scale ratio inequality:
$$\frac{F(W_2) - 1}{F(W_1) - 1} \le \frac{1 - (\tau_P/W_2)(1 - e^{-W_2/\tau_P})}{1 - (\tau_P/W_1)(1 - e^{-W_1/\tau_P})} \qquad (\forall\, W_2 > W_1 > 0).$$
(Note that this inequality constrains the *population* Fano-factor ratio; finite-sample Monte Carlo p-values for $F_{\text{obs}}(W)$ require specifying a concrete process model and rate ceiling.)

---

### 3. Proof of Theorem 3 (Renewal NBU/NWU Sign-Inversion Theorem & Scope Limit for Dependent / Hawkes Processes)

#### 3.1 Exact Renewal Theorem (Independent Intervals Only)
Assume event times form a **renewal process** with **i.i.d.** positive inter-event intervals $(\Delta t_j)$ drawn from a continuous distribution with survival function $S(x) = \mathbb{P}(X > x)$ and $\mathbb{P}(X > 0) = 1$. Carbone et al. (2006, Eq. 1) define for each interior event $t_i$:
$$H_i := \frac{2\delta t_i}{2\delta t_i + \tau_i}, \qquad \delta t_i := \min(\Delta t_{i-1}, \Delta t_i), \qquad \tau_i := \begin{cases} \Delta t_{i-2}, & \Delta t_{i-1} \le \Delta t_i, \\ \Delta t_{i+1}, & \Delta t_{i-1} > \Delta t_i. \end{cases}$$
Let $A = \{\Delta t_{i-1} \le \Delta t_i\}$. Because $(\Delta t_{i-2}, \Delta t_{i-1}, \Delta t_i, \Delta t_{i+1})$ are **mutually independent**, $\Delta t_{i-2}$ and $\Delta t_{i+1}$ are each independent of $(\Delta t_{i-1}, \Delta t_i)$, so for any Borel sets $B, C$:
$$\mathbb{P}(\delta t_i \in B, \tau_i \in C) = \mathbb{P}(\delta t_i \in B, A)\,\mathbb{P}(X \in C) + \mathbb{P}(\delta t_i \in B, A^c)\,\mathbb{P}(X \in C) = \mathbb{P}(\delta t_i \in B)\,\mathbb{P}(X \in C).$$
Thus marginally $H_i \stackrel{d}{=} \frac{U}{U + V}$ where $U := 2\min(X_1, X_2)$ and $V := X_3$ are **independent** positive random variables with Laplace transforms $F(s) := \mathbb{E}[e^{-sU}]$ and $G(s) := \mathbb{E}[e^{-sV}]$. Using $\frac{1}{u + v} = \int_0^\infty e^{-s(u+v)}\,ds$, Tonelli's theorem, and $\int_0^\infty (-F'(s))F(s)\,ds = \frac{1}{2}$:
$$\mathbb{E}[H] - \frac{1}{2} = \int_0^\infty \big(-F'(s)\big)\,\big(G(s) - F(s)\big)\,ds.$$
Integration by parts expresses both Laplace transforms in terms of $S$ (substituting $y = 2x$):
$$G(s) = 1 - 2s\int_0^\infty e^{-2sx} S(2x)\,dx, \qquad F(s) = 1 - 2s\int_0^\infty e^{-2sx} S(x)^2\,dx,$$
yielding the exact identity
$$G(s) - F(s) = 2s\int_0^\infty e^{-2sx}\big(S(x)^2 - S(2x)\big)\,dx.$$

- **NWU renewals (New Worse than Used, $S(x+y) \ge S(x)S(y)\ \forall x,y \ge 0$):** Setting $y = x$ gives $S(x)^2 - S(2x) \le 0$. If equality held for all $x \ge 0$, then $g(x) := -\ln S(x)$ would be non-decreasing, subadditive, and satisfy $g(2x) = 2g(x)$; for any integers $1 \le m < 2^k$, $2^k g(x) = g(2^k x) \le g(mx) + g((2^k - m)x) \le m g(x) + (2^k - m)g(x) = 2^k g(x)$, forcing $g(mx) = m g(x)$, hence $g(r) = r g(1)$ on dyadic rationals and $g(x) = \lambda x$ by monotonicity (exponential). Therefore, **every non-exponential NWU renewal**—including all decreasing-failure-rate laws (Gamma $k<1$, Weibull $\beta<1$, Lomax/Pareto) and **every non-degenerate scale mixture of exponentials** $S(x) = \int e^{-\lambda x}\,d\mu(\lambda)$ (strictly NWU by Cauchy–Schwarz: $S(2x) = \mathbb{E}[e^{-2\lambda x}] > (\mathbb{E}[e^{-\lambda x}])^2 = S(x)^2$)—has $G(s) < F(s)$ and $-F'(s) > 0$ for all $s > 0$, hence **$\mathbb{E}[H] < \frac{1}{2}$ strictly**.
- **NBU renewals (New Better than Used, $S(x+y) \le S(x)S(y)\ \forall x,y \ge 0$):** By the identical superadditive dyadic argument, **every non-exponential NBU renewal** (increasing failure rate / refractory / inhibited: Gamma $k>1$, Weibull $\beta>1$, shifted-exponential) satisfies **$\mathbb{E}[H] > \frac{1}{2}$ strictly**.
- **Exact Shifted-Exponential Closed Form:** For refractory renewal waiting times $X = \tau_0 + \mathrm{Exp}(\lambda)$ ($a := \lambda\tau_0 > 0$), $U \stackrel{d}{=} \lambda^{-1}(2a + E_1)$ and $V \stackrel{d}{=} \lambda^{-1}(a + E_2)$ with $E_1, E_2 \stackrel{\text{i.i.d.}}{\sim} \mathrm{Exp}(1)$. Letting $S = E_1 + E_2 \sim \mathrm{Gamma}(2, 1)$ and using $\mathbb{E}[E_1 \mid S = s] = s/2$:
  $$\mathbb{E}[H(a)] = \mathbb{E}\!\left[\frac{2a + S/2}{3a + S}\right] = \frac{1}{2} + \frac{a}{2}\int_0^\infty \frac{s e^{-s}}{3a + s}\,ds = \frac{1}{2} + \frac{a}{2}\Big[1 - 3a e^{3a} E_1(3a)\Big] \in \left(\tfrac{1}{2}, \tfrac{2}{3}\right),$$
  where $E_1(z) = \int_z^\infty t^{-1}e^{-t}\,dt$.

#### 3.2 Scope Boundary of Theorem 3: Non-Renewal Processes & Clustered Delayed-Kernel Hawkes Counterexample
Theorem 3 relies **strictly** on the independence of $(\Delta t_{i-2}, \Delta t_{i-1}, \Delta t_i, \Delta t_{i+1})$ and does **not** extend to point processes with serially dependent inter-event times. Consider a stationary linear self-exciting Hawkes process (Hawkes 1971) with conditional intensity
$$\lambda(t \mid \mathcal{H}_t) = \mu + \sum_{t_j < t} \phi(t - t_j), \qquad \phi(u) = \alpha\, g(u), \qquad \alpha := \int_0^\infty \phi(u)\,du \in (0, 1),$$
immigrant rate $\mu > 0$, and offspring delay density $g(u)$ on $(0, \infty)$. For **every** nonnegative kernel $g$, this process is genuinely **clustered**: its stationary mean rate is $\bar\lambda = \mu/(1 - \alpha)$ and its exact asymptotic count Fano factor is
$$F(\infty) := \lim_{W \to \infty} \frac{\mathrm{Var}(N(W))}{\mathbb{E}[N(W)]} = \frac{1}{(1 - \alpha)^2} > 1.$$
However, $\mathbb{E}[H] - \frac{1}{2}$ in a Hawkes process is governed by a **competition between two opposite-sign effects**:
1. *Marginal overdispersion ($\mathbb{E}[H_{\text{shuf}}] < \frac{1}{2}$):* Randomly permuting the inter-event intervals destroys serial dependence while preserving the overdispersed ($\text{CV} > 1$) marginal waiting-time law, producing an i.i.d. renewal process governed by Theorem 3 with $\mathbb{E}[H_{\text{shuf}}] < \frac{1}{2}$.
2. *Positive serial dependence ($\Delta_{\text{dep}} := \mathbb{E}[H] - \mathbb{E}[H_{\text{shuf}}] > 0$):* Conditioning on $\Delta t_{i-1} \le \Delta t_i$ selects the shorter side facing an active cluster, where the adjacent interval $\tau_i = \Delta t_{i-2}$ is also preferentially shortened by elevated conditional intensity rather than drawn independently from the unconditional marginal. Shrinking $\tau_i$ relative to the independent baseline reduces the denominator $2\delta t_i + \tau_i$ and lifts $\mathbb{E}[H]$.

Which effect dominates depends on the shape and timescale of $g(u)$:
- An instantaneous monotone-decreasing kernel with short decay ($\phi(u) = 6e^{-10u}$, $\mu=1$, $\alpha=0.6$, mean delay $0.1$) produces a large excess of near-zero intervals ($\mathbb{E}[H_{\text{shuf}}] = 0.4495$) that outweighs the $+0.0379$ dependence shift, giving $\mathbb{E}[H] = 0.4874 < \frac{1}{2}$.
- A **delayed, peaked kernel** ($\mu = 1$, $\alpha = 0.3$, $g = \mathrm{Gamma}(k=10, \theta=0.03)$ with mean $0.3$ and mode $0.27$) vanishes at zero lag ($\phi(0^+) = 0$), suppressing near-zero waiting times so that the marginal depression is small ($\mathbb{E}[H_{\text{shuf}}] = 0.4914$), allowing the positive dependence shift ($+0.0205$) to dominate and yield **$\mathbb{E}[H] = 0.5119 \pm 0.0004 > \frac{1}{2}$** despite genuine clustering ($F(\infty) = 2.041 > 1$, $F(20) = 1.993$, $\text{CV} = 1.266$, lag-1 rank $r_1 = +0.1760$).
- Even for an exponential kernel, increasing the mean delay to $1.0$ ($\mu=1$, $\alpha=0.6$) lifts $\mathbb{E}[H]$ to $0.5006 \pm 0.0004$.

**Conclusion on scope:** Self-exciting Hawkes processes do **not** universally give $\mathbb{E}[H] < \frac{1}{2}$, and observing $\bar H > \frac{1}{2}$ in the Carbone et al. (2006) $H$-test does **not** by itself eliminate clustered non-renewal (Hawkes or correlated Lévy) processes. Rather, Theorem 3 reverses the clustering interpretation strictly for **renewal** models, while our empirical NHPP + dead-time audit shows that a non-clustered smooth multi-Myr NHPP with short-chron refractory/resolution inhibition already suffices to reproduce $\bar H$ and the full $H$ CDF on GPTS2020 and CK95.

---

### 4. Heuristic PSV-to-Reversal-Rate Elasticity Diagnostic & Spherical-Harmonic VGP Mapping Limitations

#### 4.1 Internal Elasticity Contrast in Pétrélis et al. (2009)'s Saddle-Node Kramers Model
In Pétrélis et al. (2009, Eqs. 4 & 6), the phase between two coupled axisymmetric modes obeys $\dot\theta = \alpha_0 + \alpha_1\sin(2\theta) + \Delta\zeta(t)$ ($\alpha_1 = -185\text{ Myr}^{-1}$, $\Delta/\sqrt{|\alpha_1|} = 0.2$, distance to saddle-node bifurcation $\epsilon := 1 + \alpha_0/\alpha_1 \in (0, 1)$), with potential $V(\theta) = -|\alpha_1|(1-\epsilon)\theta - \frac{|\alpha_1|}{2}\cos(2\theta)$, well curvature $V''(\theta_s) = 2|\alpha_1|\sqrt{2\epsilon - \epsilon^2}$, and Kramers reversal rate
$$\lambda(\epsilon, \Delta) = \langle T \rangle^{-1} = \frac{|\alpha_1|\sqrt{2\epsilon - \epsilon^2}}{\pi}\exp\!\big(-B(\epsilon, \Delta)\big), \qquad B(\epsilon, \Delta) := \frac{2|\alpha_1|(2\epsilon)^{3/2}}{3\Delta^2}.$$
In the harmonic approximation, the intra-well phase dispersion is $\sigma_\theta = \sqrt{\Delta^2/(2V''(\theta_s))} \propto \Delta\,(2\epsilon - \epsilon^2)^{-1/4}$ (and we also compute $\sigma_\theta$ numerically from the full Boltzmann well density $p(\theta) \propto e^{-2V(\theta)/\Delta^2}$). Differentiating $\ln\sigma_\theta$ and $\ln\lambda$ yields an exact internal factor-of-$\sim 3$ elasticity contrast (for small $\epsilon$, $B \gg 1$):
$$\left.\frac{d\ln\sigma_\theta}{d\ln\lambda}\right|_{\Delta} \approx \frac{1}{6B(\epsilon) - 2} \qquad \text{(varying }\epsilon\text{)}, \qquad \left.\frac{d\ln\sigma_\theta}{d\ln\lambda}\right|_{\epsilon} = \frac{1}{2B(\epsilon)} \qquad \text{(varying }\Delta\text{)}.$$

#### 4.2 Why High-Latitude VGP Scatter $S_B$ Does NOT Rigorously Equal $\sigma_\theta$, $S_V$, or CMB $R_{\text{ND}}$
At a paleomagnetic site of geographic latitude $\lambda_s$ (colatitude $\vartheta_s = \pi/2 - \lambda_s$), a local magnetic vector $(B_N, B_E, B_Z)$ yields inclination $\tan I = B_Z/\sqrt{B_N^2 + B_E^2}$, declination $\tan D = B_E/B_N$, paleomagnetic colatitude $\cot p = \frac{1}{2}\tan I$, and VGP angular distance $\Delta = \pi/2 - \lambda_p$ via $\sin\lambda_p = \sin\lambda_s\cos p + \cos\lambda_s\sin p\cos D$. Expanding a surface geomagnetic potential with axial dipole $g_1^0$ and small axial quadrupole $g_2^0$ ($G_2 := g_2^0/g_1^0$, with $B_E = 0$, $D = 0$) gives
$$\tan I = \frac{2\sin\lambda_s + \frac{3}{2}G_2(3\sin^2\lambda_s - 1)}{\cos\lambda_s(1 + 3G_2\sin\lambda_s)} = 2\tan\lambda_s\!\left[1 - \frac{3}{4}G_2\frac{1 + \sin^2\lambda_s}{\sin\lambda_s} + O(G_2^2)\right],$$
and since $\delta(\cot p) = -\csc^2 p\,\delta p = -\sec^2\lambda_s\,\delta p = \frac{1}{2}\delta(\tan I)$, the linearized VGP angular deflection is
$$\left|\frac{\partial \Delta}{\partial (g_2^0/g_1^0)}\right| = \frac{3}{4}\cos\lambda_s\big(1 + \sin^2\lambda_s\big),$$
which **decreases toward the pole** ($0.4198$ at Valunistoye $\lambda_s = 73^\circ$, $0.2565$ at $\lambda_s = 80^\circ$, and $0$ at $\lambda_s = 90^\circ$). By contrast, an equatorial dipole perturbation ($g_1^1, h_1^1$) produces latitude-independent VGP tilt $|\partial\Delta/\partial(g_1^1/g_1^0)| = 1.0000$, and non-axisymmetric dipole-family modes ($g_2^1, h_2^1, \dots$) drive the latitude-increasing $b\lambda_s$ slope in Model G ($S_B(\lambda_s) = \sqrt{a^2 + (b\lambda_s)^2}$, Lhuillier et al. 2025) that dominates high-latitude $S_B$. Consequently:
1. **Pétrélis et al. (2009) $\sigma_\theta$ vs. $S_B$:** $\theta$ couples only two *axisymmetric* modes ($g_1^0, g_2^0$), omits all non-axisymmetric modes ($m \neq 0$), depends on unknown mode normalizations and the equilibrium angle $\theta_s(\epsilon)$, and maps to high-latitude VGP scatter with a $\cos\lambda_s$ geometric suppression factor.
2. **Meduri & Wicht (2016) $S_V$ and CMB $R_{\text{ND}}$ vs. $S_B$:** $S_V = \sigma_{|g_1^0|}/\langle|g_1^0|\rangle$ is purely an *axial-intensity* dispersion (yielding zero directional VGP scatter on its own unless combined with non-axial-dipole components); meanwhile, $D_{\text{geo}}$ is an outer-boundary (CMB) total-dipole-to-total-field ratio up to $\ell = 11$ that mixes axial and equatorial dipole, neglects surface upward-continuation attenuation $(r_o/R_E)^{\ell - 1}$ relative to $\ell = 1$ ($r_o/R_E = 0.5462$: $0.546$ at $\ell=2$, $0.298$ at $\ell=3$, $2.36\times 10^{-3}$ at $\ell=11$), retains transitional/reversing states (unlike Lhuillier's Vandamme/$45^\circ$ VGP cutoffs), and relies on polynomial Fokker–Planck extrapolated escape times for the non-reversing runs `E3R7` and `E4R78C`.

Therefore, comparing $d\ln\sigma_\theta / d\ln\lambda$, $d\ln S_V / d\ln\lambda$, and $d\ln R_{\text{ND,CMB}} / d\ln\lambda$ against empirical $d\ln S_B / d\ln\lambda$ from Lhuillier et al. (2025) is **strictly a heuristic scaling diagnostic**, not a rigorous statistical exclusion of noise or convective-vigor forcing.

## Verification

All numerical claims, algebraic identities, exact permutation tests, bistable Fokker–Planck renewal check, non-asymptotic Cox-process bounds, unbounded-rate counterexample, continuous-time MMPP maximum-likelihood / profile-likelihood calculations, Theorem 3 renewal verification, exact Hawkes–Oakes & Ogata-thinning counterexample simulations, NHPP time-rescaling / $H$-test audits, spherical-harmonic VGP sensitivities, and heuristic PSV-elasticity comparisons are reproduced offline with zero network access and deterministic seed `20260809` by `verify.py`, which passes all assertions cleanly under `python3 -W error` (`exit 0`, runtime `~38 s`).

### 1. Marginal Fits, Naidu (1975) Autocorrelation Comparison, & Theorem 1 Exact Exchangeability Tests (`50,000` Permutations)

Marginal fits on the $n = 297$ complete interior GPTS2020 chrons (and $n = 296$ excluding CNS `C34n`) show why marginal tests alone fail to reject stationary renewals: a stationary lognormal distribution passes KS cleanly ($\sigma = 1.117$, median $0.223\text{ Myr}$, KS $D = 0.0379$, $p = 0.7716$ incl. CNS; $\sigma = 1.078$, median $0.219\text{ Myr}$, $D = 0.0281$, $p = 0.9685$ excl. CNS), while Exponential ($p < 10^{-3}$), Gamma ($p < 0.002$), and Weibull ($p < 0.02$) fail. Comparing raw (Pearson) autocorrelation (cf. Naidu 1975) against rank autocorrelation demonstrates why ranks are essential across superchrons: including `C34n` suppresses raw lag-1 autocorrelation from $+0.3009$ (CNS deleted) to $+0.1036$ (full interior, with raw lag-3 dropping to $+0.0049$), whereas rank lags 1–5 remain stable ($[+0.2796, +0.2014, +0.1943, +0.2111, +0.2125]$ incl. CNS vs. $[+0.2724, +0.1933, +0.1927, +0.2049, +0.2085]$ excl. CNS).

Exact finite-sample distribution-free permutation tests ($B = 50{,}000$, resolution floor $1/(B+1) = 2.00\times 10^{-5}$) reject **all** continuous stationary renewal models across every sequence and timescale; asymptotic $\chi^2_{10}$ and Student-$t$ approximations are listed separately for reference only:

| Sequence (complete interior chrons) | $n$ | Lag-1 $r_1$ (exact $p_{\text{perm}}$) | Rank $Q(10)$ (exact $p_{\text{perm}}$; **asymp.** $\chi^2_{10}\ p_{\text{asy}}$) | Rank CUSUM (exact $p_{\text{perm}}$) | Trend $\rho$ (exact $p_{\text{perm}}$; **asymp.** $t\ p_{\text{asy}}$) |
| :--- | :---: | :---: | :---: | :---: | :---: |
| GPTS2020 full interior (incl. CNS) | 297 | $+0.2796$ ($2.00\times 10^{-5}$) | $101.13$ ($2.00\times 10^{-5}$; $3.24\times 10^{-17}$) | $2.315$ ($2.00\times 10^{-5}$) | $+0.0903$ ($0.119$; $0.120$) |
| GPTS2020 interior (CNS deleted) | 296 | $+0.2724$ ($2.00\times 10^{-5}$) | $95.48$ ($2.00\times 10^{-5}$; $4.35\times 10^{-16}$) | $2.288$ ($8.00\times 10^{-5}$) | $+0.0887$ ($0.126$; $0.128$) |
| GPTS2020 C-seq (0.77–83.65 Ma) | 187 | $+0.2300$ ($1.46\times 10^{-3}$) | $53.39$ ($2.00\times 10^{-5}$; $6.31\times 10^{-8}$) | $2.999$ ($2.00\times 10^{-5}$) | $+0.4156$ ($2.00\times 10^{-5}$; $3.31\times 10^{-9}$) |
| GPTS2020 C-seq excl. `C33n/C33r` | 185 | $+0.2258$ ($2.12\times 10^{-3}$) | $50.81$ ($4.00\times 10^{-5}$; $1.90\times 10^{-7}$) | $2.889$ ($2.00\times 10^{-5}$) | $+0.3965$ ($2.00\times 10^{-5}$; $2.32\times 10^{-8}$) |
| GPTS2020 M-seq (120.96–156.83 Ma) | 109 | $+0.3413$ ($2.80\times 10^{-4}$) | $38.72$ ($4.40\times 10^{-4}$; $2.85\times 10^{-5}$) | $2.362$ ($2.00\times 10^{-5}$) | $-0.4266$ ($4.00\times 10^{-5}$; $3.74\times 10^{-6}$) |
| CK95 C-seq interior (0.78–79.08 Ma) | 182 | $+0.2951$ ($4.00\times 10^{-5}$) | $67.14$ ($2.00\times 10^{-5}$; $1.58\times 10^{-10}$) | $2.967$ ($2.00\times 10^{-5}$) | $+0.4131$ ($2.00\times 10^{-5}$; $6.81\times 10^{-9}$) |
| GTS12 C-seq interior (0.78–79.90 Ma) | 186 | $+0.2865$ ($1.00\times 10^{-4}$) | $79.07$ ($2.00\times 10^{-5}$; $7.65\times 10^{-13}$) | $3.225$ ($2.00\times 10^{-5}$) | $+0.4475$ ($2.00\times 10^{-5}$; $1.51\times 10^{-10}$) |

- **Bistable 1D Fokker–Planck check (renewal, not Cox):** Direct integration of an overdamped 1D double-well Langevin SDE ($\dot x = x - x^3 + 0.45\,\xi(t)$, $n = 599$ barrier crossings) produces $\text{CV} = 0.998$, KS vs. Exponential $p = 0.549$, lag-1 rank $r_1 = +0.0130$ ($p = 0.750$), and $Q(10) = 8.53$ (asymp. $\chi^2_{10}\ p = 0.577$), confirming that stationary 1D bistable Fokker–Planck models produce uncorrelated renewal waiting times excluded by Theorem 1 rather than Theorem 2.

### 2. Theorem 2 Non-Asymptotic Cox-Process Bounds, Unbounded-Rate Counterexample, Multiscale Fano Ceiling, & Parametric CT-MMPP Fits

- **Operator proof checks:** The Corollary 2B majorant identity holds to relative error $< 10^{-13}$. Across 100 random 5-state **non-reversible** CTMCs, $\mathbb{P}_\pi(N([0,L])=0) \le e^{-\mu_{\min}(\gamma_s; \bar\lambda, \lambda_{\text{eff}})L}$ holds with 0 violations (max exact/bound ratio $0.9673$), and the 2-state Bernoulli chain attains $\mu_{\min}$ to $7.49\times 10^{-16}$. The exact derivative $E_h'(x) < 0$ is verified numerically to $4.23\times 10^{-7}$.
- **Dirichlet-form superchron bounds on GPTS2020** ($T_{\text{obs}} = 156.905\text{ Ma}$, $L_{\text{CNS}} = 37.314\text{ Myr}$, $\bar\lambda = 1.8992\text{ Myr}^{-1}$), **conditional on assumed rate ceiling $\lambda_{\text{up}}$ ($\lambda_{\max}$ or $\lambda_{\text{eff}}$)**:

| Assumed ceiling $\lambda_{\text{up}}$ | Max $p_0$ | $P_{\text{LE}}(\tau_c = 150\text{ yr})$ | $P_{\text{fix}}(\tau_d = 56\text{ kyr})$ | $P_{\text{LE}}(\tau_d = 56\text{ kyr})$ (4.5 Gyr) | $\tau_P^{\min}$ ($p=0.05$) | $\tau_P^{\min}$ ($p=0.01$) |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| $4.0\text{ Myr}^{-1}$ | $52.5\%$ | $\le 1.06\times 10^{-28}$ | $\le 5.75\times 10^{-28}$ | $\le 3.16\times 10^{-25}$ ($1.17\times 10^{-23}$) | $2.347\text{ Myr}$ | $1.835\text{ Myr}$ |
| $6.0\text{ Myr}^{-1}$ | $68.3\%$ | $\le 1.08\times 10^{-28}$ | $\le 2.50\times 10^{-25}$ | $\le 1.23\times 10^{-22}$ ($4.60\times 10^{-21}$) | $1.539\text{ Myr}$ | $1.198\text{ Myr}$ |
| $10.0\text{ Myr}^{-1}$ | $81.0\%$ | $\le 1.12\times 10^{-28}$ | $\le 2.11\times 10^{-21}$ | $\le 8.76\times 10^{-19}$ ($3.26\times 10^{-17}$) | $0.911\text{ Myr}$ | $0.707\text{ Myr}$ |
| $15.0\text{ Myr}^{-1}$ | $87.3\%$ | $\le 1.18\times 10^{-28}$ | $\le 5.15\times 10^{-18}$ | $\le 1.79\times 10^{-15}$ ($6.66\times 10^{-14}$) | $0.604\text{ Myr}$ | $0.467\text{ Myr}$ |
| $30.0\text{ Myr}^{-1}$ | $93.7\%$ | $\le 1.39\times 10^{-28}$ | $\le 2.19\times 10^{-12}$ | $\le 5.18\times 10^{-10}$ ($1.91\times 10^{-8}$) | $0.300\text{ Myr}$ | $0.232\text{ Myr}$ |
| $100.0\text{ Myr}^{-1}$ | $98.1\%$ | $\le 2.84\times 10^{-28}$ | $\le 2.11\times 10^{-5}$ | $\le 2.01\times 10^{-3}$ ($7.40\times 10^{-2}$) | $0.090\text{ Myr}$ | $0.069\text{ Myr}$ |
| $1{,}000.0\text{ Myr}^{-1}$ | $99.81\%$ | $\le 9.16\times 10^{-25}$ | $\le 0.288$ | $\le 1.00$ ($1.00$) | $0.0089\text{ Myr}$ | $0.0069\text{ Myr}$ |
| $10{,}000.0\text{ Myr}^{-1}$ | $99.981\%$ | $\le 1.21\times 10^{-10}$ | $\le 0.881$ | $\le 1.00$ ($1.00$) | $0.0009\text{ Myr}$ | $0.0007\text{ Myr}$ |

- **Explicit unbounded-rate counterexample:** For the 2-state reversible Cox chain with $\lambda \in \{0, 10{,}000\}\text{ Myr}^{-1}$, $\bar\lambda = 1.8992\text{ Myr}^{-1}$, and $\tau_P = 56.0\text{ kyr}$ ($p_0 = 0.999810$, $p_1 = 1.8992\times 10^{-4}$; mean quiet stay $294.86\text{ Myr}$, mean active burst $56.01\text{ kyr}$ with $560.1$ reversals/burst), exact matrix-exponential computation yields $\mathbb{P}_\pi(N([0, 37.314\text{ Myr}]) = 0) = \mathbf{0.8812}$ (Theorem 2 bound $e^{-\mu_{\min}L_{\text{CNS}}} = 0.8813$), and $2{,}000/2{,}000$ Monte Carlo realizations over $[0, 156.905\text{ Ma}]$ contain a $\ge 37.314\text{ Myr}$ gap (while its rate-free population Fano ratio remains $(F(30)-1)/(F(5)-1) = 1.0094$, with $F(5)=1108.25$, $F(30)=1118.70$).
- **Multiscale Fano factor $F(W)$:** Observed GPTS2020 values grow without saturation: $F(5)=8.50$, $F(10)=14.70$, $F(20)=31.20$, $F(30)=47.69$, with sample two-scale ratio $(F(30)-1)/(F(5)-1) = 6.224$ (vs. reversible population ceilings $1.0094$ at $\tau_d$, $1.206$ at $\tau_P = 1\text{ Myr}$, $2.266$ at $\tau_P = 5\text{ Myr}$). In 2,000 finite-sample Monte Carlo realizations of the extremal 2-state Bernoulli chain **under assumed $\lambda_{\max} = 15\text{ Myr}^{-1}$**:
  - At $\tau_P = \tau_d = 56\text{ kyr}$ (ceiling $2.46$): $0/2{,}000$ realizations reach $F_{\text{obs}}(W)$ at every $W \in \{5, 10, 20, 30\}\text{ Myr}$ ($p_{\text{MC}} = 5.00\times 10^{-4}$; max simulated $F(30) = 16.10$ vs. observed $47.69$).
  - At $\tau_P = 0.50\text{ Myr}$ (ceiling $13.88$): $F_{\text{obs}}(20) = 31.20$ gives $p_{\text{MC}} = 0.0285$ and $F_{\text{obs}}(30) = 47.69$ gives $p_{\text{MC}} = 0.0095$.
- **Parametric Continuous-Time MMPP Fits** (exact continuous-time forward likelihood via symmetric eigendecomposition cross-checked to $< 10^{-11}$ against `scipy.linalg.expm`; **model-specific parametric bounds**, not universal bounds for arbitrary stationary dynamos):

| Parametric CT-MMPP Model (Dataset) | Params | $\log L$ | BIC | MLE Rates $\hat\lambda$ ($\text{Myr}^{-1}$) | MLE $\hat\tau_P$ (Myr) | 95% / 99% Profile-LRT LB on $\tau_P$ | $2\Delta\ell(\tau_P = \tau_d)$ ($\chi^2_1\ p_{\text{asy}}$) |
| :--- | :---: | :---: | :---: | :--- | :---: | :---: | :---: |
| $K=1$ Poisson (Full GPTS2020) | 1 | $-106.847$ | $219.39$ | $[1.899]$ | — | — | — |
| $K=2$ ($\lambda_0=0$, Full) | 3 | $-27.258$ | $71.62$ | $[0.000, 2.945]$ | $3.44$ | — | — |
| $K=2$ (free, Full) | 4 | $-13.590$ | $49.98$ | $[0.445, 3.639]$ | $11.27$ | $4.57 / 3.58\text{ Myr}$ | $182.25$ ($1.56\times 10^{-41}$) |
| **$K=3$ reversible (Full, BEST BIC)** | **8** | **$+8.404$** | **$28.80$** | **$[0.047, 1.422, 4.434]$** | **$31.27$** | **$10.47 / 7.64\text{ Myr}$** | **$226.24$ ($3.94\times 10^{-51}$)** |
| $K=3$ non-reversible (Full) | 9 | $+8.414$ | $34.48$ | $[0.047, 1.422, 4.433]$ | $31.64$ (sym) | ($2\Delta\ell_{\text{NR}-\text{Rev}} = 0.020$, $p=0.888$) | — |
| $K=4$ reversible (Full) | 13 | $+11.563$ | $50.98$ | $[0.044, 1.097, 2.485, 4.811]$ | $46.06$ | — | — |
| $K=2$ (C-seq ONLY, 0–83.65 Ma, no CNS) | 4 | $-2.185$ | — | $[1.154, 4.309]$ | $28.45$ | $3.84 / 2.64\text{ Myr}$ | $68.76$ ($1.11\times 10^{-16}$) |

### 3. Theorem 3 Renewal Verification, Linear Hawkes Counterexample, & Refractory NHPP Audit

- **3A. Analytic & Monte Carlo verification of Theorem 3 (i.i.d. renewal processes ONLY):** Exact shifted-exponential $\mathbb{E}[H(a)]$ matches $1.2\times 10^5$-event Monte Carlo to $\le 0.0011$ across $a \in \{0.05, 0.10, 0.20, 0.50\}$ ($0.51862, 0.53166, 0.55032, 0.58190 > 0.500$). NWU renewals yield $\mathbb{E}[H] < 0.500$ strictly: Gamma($0.5$) $= 0.44493$, Weibull($0.6$) $= 0.44340$, Lomax($2.0$) $= 0.47981$, and exact max over 2-point scale mixtures of exponentials $= 0.499135 < 0.500$. NBU renewals yield $\mathbb{E}[H] > 0.500$ strictly: Gamma($1.5$) $= 0.53082$, Weibull($1.5$) $= 0.54523$; Poisson ($\mathrm{Exp}(1)$) $= 0.49993$.
- **3B. Exact simulation of clustered linear Hawkes processes (non-renewal boundary of Theorem 3):** Using exact Hawkes–Oakes branching-cluster generation (zero discretization error, $T = 200{,}000\text{–}400{,}000$, burn-in $50\text{–}100$, deterministic seed `20260812`) plus independent Ogata modified thinning:

| Linear Hawkes Model ($\mu = 1$) | $N$ events | $F(5) / F(20)$ (exact $F(\infty)$) | Interval CV (marg. $k$) | Lag-1 rank $r_1$ | Exact $\mathbb{E}[H]$ ($\pm$ SE) | Shuffled i.i.d. $\mathbb{E}[H_{\text{shuf}}]$ | Dep. shift $\Delta_{\text{dep}}$ |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Delayed-Gamma ($\alpha=0.3$, $\mathrm{Gamma}(10, 0.03)$, mean $0.3$)** | **571,072** | **$1.942 / 1.993$ ($2.041$)** | **$1.266$ ($0.808$)** | **$+0.1760$** | **$0.51189 \pm 0.00038$** | **$0.49137$** | **$+0.02052$** |
| Ogata thinning cross-check (same Delayed-Gamma, $T=15{,}000$) | 21,110 | — (rate $1.4073$ vs. $1.4286$) | — | — | $0.51361 \pm 0.00196$ | — | — |
| Exponential fast ($\alpha=0.6$, $\mathrm{Exp}(\text{mean } 0.1)$) | 499,240 | $5.923 / 6.191$ ($6.250$) | $1.871$ ($0.437$) | $+0.2823$ | $0.48736 \pm 0.00046$ | $0.44951$ | $+0.03786$ |
| Exponential matched ($\alpha=0.3$, $\mathrm{Exp}(\text{mean } 0.3)$) | 286,827 | $1.945 / 2.006$ ($2.041$) | $1.268$ ($0.722$) | $+0.1263$ | $0.49526 \pm 0.00057$ | $0.47571$ | $+0.01954$ |
| Exponential slower ($\alpha=0.6$, $\mathrm{Exp}(\text{mean } 1.0)$) | 503,414 | $4.014 / 5.632$ ($6.250$) | $1.365$ ($0.782$) | $+0.1685$ | $0.50063 \pm 0.00041$ | $0.48630$ | $+0.01433$ |

  This directly confirms that clustered non-renewal Hawkes processes can yield **$\mathbb{E}[H] \approx 0.512 > 1/2$** (exceeding $1/2$ by $>31\sigma$), whereas destroying serial dependence by shuffling drops every model below $1/2$ as predicted by Theorem 3 for independent intervals.
- **3C. Time-rescaling & Monte Carlo refractory NHPP audit (`1,500` runs each):**
  - **GPTS2020 C-seq** (deg-2 log-poly NHPP): rescaled $\text{CV} = 0.981 < 1$, Gamma $k = 1.293$ (NBU, LRT vs. Exp $p = 7.81\times 10^{-3}$), residual lag-1 Spearman $r_1 = +0.0414$ ($p = 0.576$). Observed $\bar H = 0.5234$, KS $D = 0.1145$. Smooth NHPP with $\tau_{\text{ref}} = 0$ gives $p(\bar H) = 0.1100$, $p(D) = 0.0160$; adding the observed minimum chron duration $\tau_{\text{ref}} = 23\text{ kyr}$ gives $\mathbb{E}[\bar H] = 0.5258$, **$p(\bar H) = 0.5627$, $p(D) = 0.3807$**.
  - **GPTS2020 M-seq** (deg-3 log-poly NHPP): rescaled $\text{CV} = 0.751 < 1$, Gamma $k = 1.615$ ($p = 3.05\times 10^{-4}$), residual $r_1 = +0.1746$ ($p = 0.072$). Observed $\bar H = 0.5613$, $D = 0.1896$. Smooth NHPP with $\tau_{\text{ref}} = 0$ fails ($p(\bar H) = 0.0060$, $p(D) = 0.0013$); with $\tau_{\text{ref}} = 35\text{ kyr}$, $\mathbb{E}[\bar H] = 0.5436$, **$p(\bar H) = 0.1980$, $p(D) = 0.2167$**.
  - **CK95 C-seq** (deg-2 log-poly NHPP): rescaled $\text{CV} = 0.934 < 1$, Gamma $k = 1.371$ ($p = 1.42\times 10^{-3}$), residual $r_1 = +0.0986$ ($p = 0.187$). Observed $\bar H = 0.5367$, $D = 0.1377$. Smooth NHPP with $\tau_{\text{ref}} = 0$ fails ($p(\bar H) = 0.0327$, $p(D) = 0.0020$); with $\tau_{\text{ref}} = 25\text{ kyr}$, $\mathbb{E}[\bar H] = 0.5273$, **$p(\bar H) = 0.2913$, $p(D) = 0.1413$**.

### 4. GPTS2020 CMB Heat-Flux Estimates, Spherical-Harmonic VGP Check, & Heuristic PSV-Elasticity Comparison

- **Olson & Amit (2015) Eq. (3) on GPTS2020:** Peak 5-Myr sliding rate is $6.80\text{ Myr}^{-1}$ (151.5–156.5 Ma); present 0–5 Ma rate is $4.40\text{ Myr}^{-1}$ (0–31 Ma: $4.161\text{ Myr}^{-1}$, 31–74 Ma: $1.279\text{ Myr}^{-1}$, 0–10 Ma: $4.80\text{ Myr}^{-1}$, 66–73 Ma: $1.00\text{ Myr}^{-1}$). With $q_s/q_p = 0.725$, peak Late Jurassic flux is $q_{\max}/q_p = 1.192$ (linear) / $1.219$ ($q^{1/2}$) for $N_p = 4.0\text{ Myr}^{-1}$, or $1.150$ / $1.169$ for $N_p = 4.40\text{ Myr}^{-1}$.
- **Spherical-harmonic VGP mapping check:** Direct numerical spherical trigonometry matches the exact analytical linearized formula $|\partial\Delta/\partial(g_2^0/g_1^0)| = \frac{3}{4}\cos\lambda_s(1+\sin^2\lambda_s)$ to $< 2\times 10^{-4}$ across $\lambda_s \in \{0^\circ, 30^\circ, 73^\circ, 80^\circ, 89^\circ\}$ ($0.7500, 0.8118, 0.4198, 0.2565, 0.0262$), whereas $|\partial\Delta/\partial(g_1^1/g_1^0)| = 1.0000$ at all latitudes; CMB-to-surface relative amplitude $(r_o/R_E)^{\ell-1}$ ($r_o/R_E = 0.5462$) attenuates from $0.5462$ ($\ell=2$) and $0.2984$ ($\ell=3$) to $2.36\times 10^{-3}$ ($\ell=11$).
- **Heuristic PSV-to-reversal-rate elasticity comparison (suggestion only; no formal $>95\%$ exclusion claimed):**
  - **Lhuillier et al. (2025) Table 2 (empirical $d\ln S_B / d\ln\lambda$, 66–73 Ma vs. 0–10 Ma):** Vandamme cutoff ($25.3^\circ \to 25.1^\circ$): $-0.0067$ (95% CI $[-0.1055, +0.0920]$ regime $3.25\times$; $[-0.0793, +0.0692]$ local $4.80\times$); $45^\circ$ cutoff ($24.2^\circ \to 23.4^\circ$): $-0.0285$ (95% CI $[-0.1219, +0.0649]$ regime; $[-0.0916, +0.0488]$ local); no cutoff ($32.9^\circ \to 31.4^\circ$): $-0.0396$ (95% CI $[-0.1944, +0.1153]$ regime; $[-0.1462, +0.0867]$ local).
  - **Meduri & Wicht (2016) Tables 1–3 (homogeneous-$Ra$ 3D dynamo proxies, not surface $S_B$):** `E3R7 -> E3R9` ($E=10^{-3}$, Temp) gives $d\ln S_V/d\ln\lambda = +0.2606$, $d\ln R_{\text{ND,CMB}}/d\ln\lambda = +0.1531$; `E4R78C -> E4R106C` ($E=3\times 10^{-4}$, Chem) gives $+0.1927$ and $+0.1188$.
  - **Pétrélis et al. (2009) Eqs. (4) & (6) (internal phase spread $\sigma_\theta$, not surface $S_B$):** Benchmark $\langle T\rangle = 173.0\text{ kyr}$ at $\epsilon = 0.1$ (vs. published $\simeq 170\text{ kyr}$). Across the $1.279 \to 4.161\text{ Myr}^{-1}$ ($3.25\times$) jump ($B_{\text{lo}} = 3.24, B_{\text{hi}} = 1.89$), varying $\Delta$ only ($\times 1.254$) gives internal elasticity $+0.1919$ (harmonic) / $+0.1835$ (exact Boltzmann well), whereas varying $\epsilon$ only ($0.1678 \to 0.1173$, $\delta = 5.04\%$) gives $+0.0700$ (harmonic) / $+0.0535$ (exact well)—a $2.74\times$ (harmonic) to $3.43\times$ (exact-well) internal contrast—while predicting a $+23.3\%$ jump in $\sigma_\theta$ from CNS onset ($\epsilon = 0.2895$) to 31–74 Ma ($\epsilon = 0.1678$), qualitatively paralleling Lhuillier's observed $+19.9\%$ (Vandamme) / $+14.7\%$ ($45^\circ$) CNS-exit $S_B$ jump.

## Sources

All sources below were directly opened and verified. *(Note: the catalog URL `https://pages.jh.edu/polson1/pdfs/TomoDynamo.pdf` for Olson et al. 2010 returned HTTP 403 behind Cloudflare and was not bypassed; Olson–Amit CMB heat-flux scalings are drawn directly from Olson & Amit 2015.)*

1. **Ogg, J. G. (2020).** "Geomagnetic Polarity Time Scale," *Geologic Time Scale 2020*, Vol. 1, Ch. 5 (Elsevier). GPTS2020 boundaries from `GPTS_v2.xlsx` (Zenodo `10.5281/zenodo.18449643`, SHA256 `f886f9c5a1f9ec064ab3206884912465720360d7fb496be48d33f7344a093953`), cross-checked with PmagPy (`gts20`, `ck95`, `gts12`).
2. **Naidu, P. S. (1975).** *Second-order statistical structure of geomagnetic field reversals.* J. Geophys. Res., 80(5), 803–806 (`doi:10.1029/JB080i005p00803`; bibliographic metadata & official abstract verified via CrossRef/OpenAlex).
3. **Hawkes, A. G. (1971).** *Spectra of some self-exciting and mutually exciting point processes.* Biometrika, 58(1), 83–90 (`doi:10.1093/biomet/58.1.83`; verified via CrossRef).
4. **Lhuillier, F., Lebedev, I. E., Tikhomirov, P. L., & Pavlov, V. E. (2025).** *Is the geodynamo characterized by a distinct geomagnetic secular variation regime during the Cretaceous Normal Superchron?* JGR: Solid Earth, 130, e2024JB030928 (`doi:10.1029/2024JB030928`).
5. **Olson, P. L., & Amit, H. (2015).** *Mantle superplumes induce geomagnetic superchrons.* Front. Earth Sci., 3:38 (`doi:10.3389/feart.2015.00038`).
6. **Meduri, D. G., & Wicht, J. (2016).** *A simple stochastic model for dipole moment fluctuations in numerical dynamo simulations.* Front. Earth Sci., 4:38 (`doi:10.3389/feart.2016.00038`).
7. **Pétrélis, F., Fauve, S., Dormy, E., & Valet, J.-P. (2009).** *A simple mechanism for the reversals of Earth's magnetic field.* Phys. Rev. Lett., 102, 144503 (`arXiv:0806.3756`).
8. **Carbone, V., Sorriso-Valvo, L., Vecchio, A., Lepreti, F., Veltri, P., Harabaglia, P., & Guerra, I. (2006).** *The clustering of polarity reversals of the geomagnetic field.* Phys. Rev. Lett., 96, 128501 (`arXiv:physics/0603086`).
9. **Müller, N. P., Gissinger, C., & Pétrélis, F. (2026).** *Magnetic reversals in a geodynamo model with a stably-stratified layer.* PEPI, 371, 107502 (`arXiv:2508.17777`).
10. **Raphaldini, B., Ciro, D., Medeiros, E. S., Massaroppe, L., & Trindade, R. I. F. (2020).** *Evidence for crisis-induced intermittency during geomagnetic superchron transitions.* Phys. Rev. E, 101, 022206 (`arXiv:1905.05834`).
11. **Wikipedia contributors (2026).** *Dynamo theory* (`https://en.wikipedia.org/wiki/Dynamo_theory`).

## Comparison with known results

- **Earlier Physics Commons submissions:** Only our prior submission [#11604](https://github.com/OpenRSI-Foundation/physics-commons/issues/11604) matches `PC-809`; this Round-2 revision addresses both review points and syncs all issue sections (`CHANGES.md`).

1. **Extending Naidu (1975) to exact distribution-free renewal rejection:** Naidu (1975, `doi:10.1029/JB080i005p00803`) first showed from autocorrelations that polarity intervals are not independent. Raw correlation drops across superchrons ($+0.3009$ excl. CNS to $+0.1036$ incl. CNS), while lognormal fits pass marginal KS ($p=0.77\text{–}0.97$). Theorem 1 rejects **all** continuous stationary renewals (incl. heavy-tailed and 1D bistable Fokker–Planck models) via exact rank permutations ($B=50{,}000$) at distribution-free **$p_{\text{perm}}=2.00\times 10^{-5}$** (asymp. $\chi^2_{10}$ $3.24\times 10^{-17}$ full, $4.35\times 10^{-16}$ excl. CNS), with opposite trends on C-seq ($\rho=+0.4156$) and M-seq ($\rho=-0.4266$).
2. **Rate-bounded Cox bounds vs. parametric CT-MMPP:** Stationary 1D bistable Fokker–Planck models (Meduri & Wicht 2016; Pétrélis et al. 2009) give exponential renewals covered by Theorem 1, not Cox processes. For **rate-bounded stationary ergodic Cox processes**, Theorem 2 proves $\tau_P^{\min}=0.300\text{–}2.347$ Myr ($p=0.05$) for $\lambda_{\text{up}}=30\text{–}4$/Myr and verifies a $\tau_P=56$ kyr counterexample ($\lambda\in\{0,10^4\}$/Myr, $P=0.8812$) showing a ceiling is essential. Separately, parametric $K=3$ CT-MMPP gives model-specific 95% LB $\tau_P\ge 10.47$ Myr ($K=2$ C-seq: $\ge 3.84$ Myr).
3. **Restricting Carbone et al. (2006)'s $H$-test sign law to renewals:** Theorem 3 proves for **independent intervals only** that NWU renewals give $\mathbb{E}[H]<1/2$ and NBU renewals give $\mathbb{E}[H]>1/2$. For dependent intervals, a clustered delayed-Gamma Hawkes counterexample ($\mu=1,\alpha=0.3,\mathrm{Gamma}(10,0.03)$) yields $\mathbb{E}[H]=0.5119\pm 0.0004>1/2$, so $H$ does not eliminate Hawkes/Lévy clustering; a refractory NHPP (23–35 kyr) already matches $\bar H$ and KS $D$ on GPTS2020/CK95.
4. **Heuristic PSV context:** Spherical harmonics show reduced proxies ($\sigma_\theta,S_V,R_{\text{ND,CMB}}$) do not map rigorously onto Lhuillier et al. (2025)'s $S_B$ (no $>95\%$ exclusion), leaving Pétrélis et al. (2009)'s $\sim 3\times$ internal contrast as heuristic motivation for 3D synthetic-$S_B$ tests (Müller et al. 2026).
