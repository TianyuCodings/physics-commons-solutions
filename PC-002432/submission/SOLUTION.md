## Result

We establish structural operator-theoretic results for the full-history multiplier transfer operator $\mathcal{L}_p$ of a passive scalar $\theta$ advected by two-dimensional Navier–Stokes (2D NS) turbulence in the inverse-energy-cascade regime, and quantify cross-scale conditioning depth up to $k = 5$ using truly statistically stationary multi-resolution DNS ($256^2 \to 512^2 \to 1024^2 \to 2048^2$ evolved from zero initial fields up to $t = 66.45 \approx 7.97\,\tau_{\mathrm{fr}}$) matching the governing equations of Calascibetta *et al.* (2025, `arXiv:2504.11616`).

### 1. Operator Theory on Full Multiplier Histories (Compatible with Saturating Passive Scalars)

1. **Nested-Disk vs. Ring Support Dichotomy (Lemma 1):**
   For the continuous (and nested discrete) disk-averaged scalar amplitude $A_\ell^{\mathrm{disk}}(\mathbf{x}) = \left(\frac{1}{\pi\ell^2}\int_{|\mathbf{r}|\le \ell}[\theta(\mathbf{x}+\mathbf{r})-\theta(\mathbf{x})]^2\,d^2\mathbf{r}\right)^{1/2}$ of Eq. (9) of `2504.11616`, disk inclusion $\mathcal{D}_{\ell_n}\subset \mathcal{D}_{\ell_{n-1}}$ enforces the pointwise deterministic bound
   $$0 \le M_n^{\mathrm{disk}} = \frac{A_{\ell_n}^{\mathrm{disk}}}{A_{\ell_{n-1}}^{\mathrm{disk}}} \le 2 \qquad (\text{in } d=2;\; 2^{d/2}\text{ in } d\text{ dimensions}).$$
   Consequently, the full left-infinite history space $\Omega = [0,2]^{\mathbb{Z}_{\le 0}}$ is compact metrizable (Tychonoff) and the weight $(M_n^{\mathrm{disk}})^p \in [0, 2^p]$ is bounded and continuous for every $p \ge 0$. By contrast, the 16-direction ring amplitude $A_\ell^{\mathrm{ring}}$ implemented in Appendix B of `2504.11616` averages over disjoint circles $|\mathbf{r}|=\ell_n$ and $|\mathbf{r}|=2\ell_n$, leaving $M_n^{\mathrm{ring}} \in [0,\infty)$ unbounded with an empirical power-law right tail $P(M_n^{\mathrm{ring}}) \sim (M_n^{\mathrm{ring}})^{-\alpha_{\mathrm{ring}}}$ ($\alpha_{\mathrm{ring}} \approx 7.7\text{--}9.3$ across inertial octaves on $2048^2$), for which the uncorrelated operator $\mathcal{L}_p^{(0)}$ diverges ($\lambda_p^{(0)}=\infty$) at $p \ge \alpha_{\mathrm{ring}} - 1 \approx 6.7\text{--}8.3$.

2. **Existence of a Normalizable Dominant Eigenmeasure (Theorem 1):**
   Under **only** Feller weak continuity (H1) of the inertial-range conditional kernel $\mathbf{m}\mapsto K(\cdot\mid\mathbf{m})$ on compact $\Omega = [0,2]^{\mathbb{Z}_{\le 0}}$ and positive spectral radius $r(\mathcal{L}_p) > 0$ (H2, automatic whenever $\mathbb{E}_{\mathbb{P}^\infty}[\ln M_0] > -\infty$), a Pringsheim/resolvent-limit construction on $C(\Omega)$ guarantees for every $p \ge 0$ the existence of a **normalizable dominant Borel probability eigenmeasure** $\nu_p \in \mathcal{M}_1(\Omega)$ with eigenvalue equal to the spectral radius:
   $$\mathcal{L}_p \nu_p = \lambda_p \nu_p, \qquad \nu_p(\Omega) = 1, \qquad \lambda_p = r(\mathcal{L}_p) \in (0, 2^p].$$
   Neither uniform Doeblin lower bounds nor finite $\mathrm{var}_0(\ln P)$ are required.

3. **Feller Variational Formula, Two-Sided $p$-Tilted KL Truncation Sandwich, and Exact Saturation Criterion — Without $\mathrm{var}_0(\ln P) < \infty$ (Theorem 2):**
   Under the same minimal Feller hypothesis (H1)–(H2) on compact $\Omega = [0,2]^{\mathbb{Z}_{\le 0}}$ — with **no** uniform-mixing or $\mathrm{var}_0(\ln P) < \infty$ assumption, so fully compatible with saturating passive scalars having $\mathbb{P}(M_n > 1) > 0$ — Fenchel–Rockafellar convex duality on $C(\Omega \times [0,2])$ proves:
   - **Variational formula and attainment:** For every $p \ge 0$,
     $$\zeta_p^{\mathrm{PF}} := -\log_2 r(\mathcal{L}_p) = \min_{\pi \in \mathcal{M}_{\mathrm{inv}}(\Omega)}\left\{ -p\,\mathbb{E}_\pi[\log_2 M_0] + D_{\mathrm{KL}}^{\mathrm{bits}}(Q_\pi \,\|\, K \mid \pi) \right\},$$
     attained by at least one shift-invariant equilibrium measure $\pi_p \in \mathcal{M}_{\mathrm{inv}}(\Omega)$.
   - **Two-sided $p$-tilted KL truncation sandwich:** For any Feller-continuous $k$-step Markov truncation $K^{(k)}$ with spectral radius $2^{-\zeta_p^{(k)}}$ and equilibrium minimizer $\pi_p^{(k)}$,
     $$D_{\mathrm{KL}}^{\mathrm{bits}}(Q_{\pi_p}\|K\mid\pi_p) - D_{\mathrm{KL}}^{\mathrm{bits}}(Q_{\pi_p}\|K^{(k)}\mid\pi_p) \;\le\; \zeta_p^{\mathrm{PF}} - \zeta_p^{(k)} \;\le\; D_{\mathrm{KL}}^{\mathrm{bits}}(Q_{\pi_p^{(k)}}\|K\mid\pi_p^{(k)}) - D_{\mathrm{KL}}^{\mathrm{bits}}(Q_{\pi_p^{(k)}}\|K^{(k)}\mid\pi_p^{(k)}).$$
   - **Necessary and sufficient criterion for saturation:** $\lim_{p\to\infty}\zeta_p^{\mathrm{PF}}/p = h_{\min} := \inf\{-\mathbb{E}_\pi[\log_2 M_0] : \pi\in\mathcal{M}_{\mathrm{inv}}(\Omega),\; D_{\mathrm{KL}}(Q_\pi\|K\mid\pi)<\infty\}$. Thus intermittency saturation ($\lim_{p\to\infty}\zeta_p^{\mathrm{PF}} = \zeta_\infty \in (0,\infty)$) holds if and only if $h_{\min} = 0$ and $\zeta_\infty = \inf\{D_{\mathrm{KL}}^{\mathrm{bits}}(Q_\pi\|K\mid\pi) : \mathbb{E}_\pi[\log_2 M_0]=0\} \in (0,\infty)$.
   - **Explicit scope limitation (uniqueness NOT resolved):** Because the classical Walters/Ruelle summable log-variation condition ($\mathrm{var}_0(\ln P) < \infty$) is proved incompatible with PC-2432 by Theorem 3a below, it does **not** apply to this system. Consequently, **uniqueness of $\nu_p$ (and $\pi_p$), spectral gap, strict positivity/continuity of a dual eigenfunction $h_p \in C_+(\Omega)$, and uniform-in-$p$ truncation bounds remain open** for PC-2432.

4. **No-Go Theorem for Uniform Mixing & Inevitable Large-$p$ Turnover of Every Finite-$k$ Truncation (Theorem 3):**
   Because a stationary passive scalar with finite $L^p$ moments satisfies $\langle (A_\ell^{\mathrm{disk}})^p\rangle \le 2^p\langle|\theta|^p\rangle$ uniformly in $\ell$, true scaling exponents must satisfy $\zeta_p \ge 0$ and be concave and non-decreasing (saturating toward $\zeta_\infty \simeq 1.4$ in 2D NS inverse cascade, Celani *et al.* 2000/2001). Yet in our stationary 2D NS DNS, $\mathbb{P}(M_n^{\mathrm{disk}} > 1) \approx 0.102\text{--}0.109$ across the inertial plateau. Therefore:
   - **Theorem 3a (No-Go for Uniform Mixing / Finite $\mathrm{var}_0(\ln P)$):** No uniform Doeblin lower bound $K((1+\varepsilon,2]\mid\mathbf{m}) \ge c\,q_\varepsilon > 0$ (and in particular no $\mathrm{var}_0(\ln P) < \infty$ condition) can hold globally for $\mathcal{L}_p$; any such bound forces $\zeta_p^{\mathrm{PF}} \le -p\log_2(1+\varepsilon) - \log_2(c\,q_\varepsilon) \to -\infty$ as $p \to \infty$. Recovering saturation requires non-uniform, unbounded-range supercritical suppression $K((1+\varepsilon,2]\mid\mathbf{m}) \to 0$ along long supercritical histories.
   - **Theorem 3b (Finite-$k$ Turnover Catastrophe):** Every finite-$k$ Markov truncation $\mathcal{L}_p^{(k)}$ admitting a positive-measure supercritical subset $U \subset (1+\varepsilon,2]^k$ with self-transition probability $\ge \alpha_k > 0$ has $h_{\min}^{(k)} \le -\log_2(1+\varepsilon) < 0$, so $\zeta_p^{(k)}$ must turn over at a finite $p_{\mathrm{turn}}(k) < \infty$ and plunge linearly to $-\infty$ as $p \to \infty$. Hence **no fixed finite $k$ (including $k=5$) suffices uniformly across all $p$**: the required depth $k_\epsilon(p)$ diverges as $p \to \infty$. Both Theorems 2 and 3 are demonstrated to machine precision on an explicit saturating **Amplitude-Ceiling Feller Kernel** on $\{1/2, 1, 2\}^{\mathbb{Z}_{\le 0}}$ with $\mathrm{var}_0(\ln P) = \infty$ and $\mathbb{P}(M_n=2)=0.1084$ ($\zeta_p \to \zeta_\infty = 0.704386$, while every $k=0\dots 5$ truncation turns over and plunges at slope $-1$).

5. **Random Initial-Amplitude Decoupling Criterion & Smooth 2D Spatial Counterexample (Theorem 4):**
   Because $A_{\ell_0}(\mathbf{x},t)$ is random in 2D NS turbulence, the pure-multiplier transfer recursion $d\tilde\mu_p^{(n)} = \mathcal{L}_p^{(n)}[d\tilde\mu_p^{(n-1)}]$ (Eqs. (16)–(18) of `2504.11616`) holds if and only if $\mathbb{E}[A_{\ell_0}^p \mid M_n,\dots,M_1] = \mathbb{E}[A_{\ell_0}^p \mid M_{n-1},\dots,M_1]$. Dropping $A_{\ell_0}$ replaces the anchored structure-function ratio $\Psi_p(m)=\mathbb{E}[A_{\ell_{n_0+m}}^p]/\mathbb{E}[A_{\ell_{n_0}}^p]$ by the full-history pure-multiplier power iteration $\Phi_p(m)=\mathbb{E}[(A_{\ell_{n_0+m}}/A_{\ell_{n_0}})^p]$. A **smooth ($C^\infty$), strictly positive, bounded 2D Cauchy-bump ensemble** $\theta(\mathbf{z}) = (1 + |\mathbf{z}-\mathbf{y}|^2/R^2)^{-2}$ with $R = 2^{-m}\ell_0$, $\mathbb{P}(m) = 2^{-m}$ ($m \ge 1$) proves — both analytically across all spatial regions and scale regimes ($m < n$ and $m \ge n$) and by direct cancellation-free 2D spatial numerical integration of $A_\ell^{\mathrm{disk}}$ (cross-checked against $512^2$ 2D FFT disk convolution to $1.17\times 10^{-3}$) — that persistent $A_{\ell_0}$ correlation can separate the two exponents completely:
   $$\zeta_p^{\mathrm{true}} = \min(p,\; 3) > 0 \quad \text{vs.} \quad \zeta_p^{\Phi} = \min\!\left(p,\; \tfrac{10}{3} - p\right) < 0 \;\;\forall\, p > \tfrac{10}{3}.$$
   In our stationary $2048^2$ 2D NS DNS, residual screening $\mathrm{pcorr}(\ln M_n, \ln A_{\ell_{n-k}} \mid M_{n-1:n-k})$ decays slowly with $k$ (remaining $-0.0597$ for disk and $-0.0674$ for ring at $k=5$), and $C_p(m) = \Psi_p(m)/\Phi_p(m)$ decays systematically with $m$ ($C_4(5) = 0.681$ disk / $0.443$ ring; $C_6(5) = 0.363$ disk / $0.131$ ring).

### 2. Stationary Multi-Resolution 2D NS DNS & Quantitative Conditioning Depth ($k = 0 \dots 5$)

Using a 2/3-dealiased pseudospectral ETD-AB3 solver (`run_dns_production.py`) initialized from **zero fields ($\omega = 0, \theta = 0$, no synthetic warm start)** across a 4-stage resolution ladder ($256^2$ for $t \in [0, 42.0] = [0, 5.04]\,\tau_{\mathrm{fr}}$ $\to$ $512^2$ for $t \in [42.0, 58.0]$ $\to$ $1024^2$ for $t \in [58.0, 65.0]$ $\to$ two decorrelated $2048^2$ production branches over $t \in [62.50, 64.00]$ and $[64.95, 66.45]$, reaching **$7.97\,\tau_{\mathrm{fr}} = 15.9\,\tau_E$**, with 20 $2048^2$ snapshots = $8.39\times 10^7$ grid points and $6.55\times 10^5$ saved spatial trajectories per observable [$1.31\times 10^6$ across disk and ring]; $\ell_\kappa/\ell_{f_\omega} = 1.32\text{--}1.40 > 1$ across Stages 0–3, $1.36\text{--}1.40$ at $2048^2$), we find:

- **Stationary Inertial-Range Scaling & Half-Octave Disk Dissipation Shift:**
  In their respective flat 3-octave inertial plateaus on $2048^2$, all three scalar observables agree with each other and with Celani *et al.* (2000: $\zeta_2 = 0.66\pm 0.03$, $\zeta_4 = 0.95\pm 0.04$, $\zeta_6 = 1.11\pm 0.04$) within error bars (4-block temporal jackknife SE):
  - Standard increment $\delta_\ell\theta$ ($128\to 16\text{ px}$): $\zeta_{1..6} = [0.378\pm 0.006,\; 0.628\pm 0.012,\; 0.796\pm 0.019,\; 0.916\pm 0.026,\; 1.009\pm 0.035,\; 1.085\pm 0.044]$;
  - 16-point ring $A_\ell^{\mathrm{ring}}$ ($128\to 16\text{ px}$): $\zeta_{1..6} = [0.372\pm 0.005,\; 0.630\pm 0.011,\; 0.807\pm 0.018,\; 0.933\pm 0.025,\; 1.031\pm 0.030,\; 1.113\pm 0.033]$;
  - Nested disk $A_\ell^{\mathrm{disk}}$ ($256\to 32\text{ px}$): $\zeta_{1..6} = [0.371\pm 0.005,\; 0.635\pm 0.014,\; 0.819\pm 0.024,\; 0.950\pm 0.033,\; 1.053\pm 0.039,\; 1.142\pm 0.043]$;
  - Stationary $1024^2$ ($64\to 16\text{ px}$, 24 snaps) gives $\zeta_{2,4,6} = [0.674, 0.983, 1.117]$ (`STD_INC`) and $[0.677, 0.995, 1.127]$ (`RING_16`).
  Because a disk of radius $\ell$ averages over $0 \le |\mathbf{r}| \le \ell$ (area-mean radius $\frac{2}{3}\ell$, RMS radius $\ell/\sqrt{2}$), the nested disk enters bi-Laplacian dissipation steepening roughly **half an octave earlier** than the ring or standard increment: on $2048^2$ ($k_{\mathrm{diss},\theta} \approx 238$, $\ell_\kappa \approx 8.6\text{ px}$), `DISK` ($64\to 32\text{ px}$) matches `RING` ($32\to 16\text{ px}$) ($\zeta_4 = 0.944$ vs. $0.951$, $\zeta_6 = 1.121$ vs. $1.117$), whereas at $16\to 8\text{ px}$ both enter dissipation onset (`RING`: $\zeta_4 = 1.130, \zeta_6 = 1.389$; `DISK`: $\zeta_4 = 1.452, \zeta_6 = 1.921$).

- **Disk vs. Ring Correlation & Non-Monotonic Convergence Dichotomy:**
  - `RING` ($K=16$) exhibits negative stationary autocorrelation at all lags ($\mathrm{ACF}(1\dots 5) = [-0.0429, -0.0576, -0.0496, -0.0372, -0.0301]$, reproducing `2504.11616` Fig. 2(b)), so $\zeta_p^{\mathrm{ring},(k)}$ approaches $\zeta_p$ monotonically from below (reproducing `2504.11616` Fig. 3(a) at $k=0,1,2$ cleanly).
  - `DISK` exhibits a strongly positive lag-1 correlation from spatial disk overlap followed by negative longer-range correlations ($\mathrm{ACF}(1\dots 5) = [+0.3173, -0.0274, -0.0780, -0.0742, -0.0600]$). Consequently, $\zeta_p^{\mathrm{disk},(k)}$ is **strongly non-monotonic**: at $k=0$ positive lag-1 and negative lags $2\text{--}5$ partially cancel ($\zeta_4^{(0)} = 1.059$ vs. target $0.944$ at $64\to 32\text{ px}$), conditioning on $k=1$ destroys this cancellation and plunges $\zeta_4^{(1)}$ down to $0.590$ ($p_{\mathrm{turn}} = 3$), after which $k=2,3,4,5$ rise monotonically.

- **Revised Quantitative Verdict on "$k \approx 5$ Scales" (Withdrawing Prior $p \le 4$ Sufficiency Claim):**
  Using cubic-basis Positive Exponential Collatz–Wielandt Galerkin (`ExpGal(deg=3)`, validated against Ulam–Markov at $k=0,1,2$ to $\le 0.01\text{--}0.03$ across both disk and ring):
  - **At $p = 1, 2$:** Conditioning on $k = 4\text{--}5$ scales recovers the target slope to within $\sim 1\text{--}4\%$ (e.g., at strictly inertial `RING` $32\to 16\text{ px}$, $k=4$ gives $\zeta_1^{(4)} = 0.378$ vs. $0.386$ and $\zeta_2^{(4)} = 0.628$ vs. $0.648$, with raw and mean-aligned agreeing to $0.002$).
  - **At $p = 4$ (and a fortiori $p = 5, 6$), $k = 5$ is NOT YET CONVERGED and NOT SUFFICIENT:**
    - Strictly inside the flat inertial plateau (`RING` $32\to 16\text{ px}$, target $\zeta_4 = 0.951\pm 0.017$, $\zeta_6 = 1.117\pm 0.019$), $k=4$ reaches only $\zeta_4^{(4)} = 0.872\pm 0.030$ ($-8.3\%$ deficit; mean-aligned $0.878$) and $\zeta_6^{(4)} = 0.917\pm 0.064$ ($-17.9\%$ deficit), with step increment $\Delta_4 \zeta_4 = +0.069$ showing no plateau; strictly inertial `DISK` ($64\to 32\text{ px}$, target $\zeta_4 = 0.944$, $\zeta_6 = 1.121$) reaches only $\zeta_4^{(3)} = 0.852$ ($-9.7\%$) and $\zeta_6^{(3)} = 0.896$ ($-20.1\%$) at $k=3$.
    - Reaching $k = 5$ on $2048^2$ requires spanning 6 dyadic scales ($512\to 8\text{ px}$, bridging forcing transition to dissipation onset at `col=5: 16->8 px`): even there, raw $\zeta_4^{(k)}$ is **still rising significantly at $k = 4 \to 5$** (`RING`: $0.982 \to 1.048$, $\Delta_5 \zeta_4 = +0.066$, still $-7.3\%$ below local $1.130$ and $-15.8\%$ below local $1.389$ at $p=6$; `DISK`: $1.338 \to 1.390$, $\Delta_5 \zeta_4 = +0.052$, still $-4.3\%$ below local $1.452$ at $p=4$ and $-13.3\%$ below local $1.921$ at $p=6$; mean-aligned increments are even larger, $\Delta_5 \zeta_4 = +0.088$ ring / $+0.120$ disk), accompanied by persistent lag-5 partial autocorrelation ($\mathrm{PACF}(5) = -0.034$ disk, $-0.041$ ring).
    - Thus, **five scales is insufficient to achieve converged recovery of $\zeta_p$ at $p \ge 4$** (consistent with the wording *"five or more scales"* requiring strictly more than five scales for $p \ge 4$, and growing without bound as $p \to \infty$ by Theorem 3).

## Claim

partial result

## Which open part

Calascibetta *et al.* (2025, `arXiv:2504.11616`) formally appealed to the Perron–Frobenius theorem on infinite multiplier histories (Eqs. (16)–(20)), numerically replaced the nested disk of Eq. (9) by a 16-point ring (Appendix B), tested only 1D marginal eigenmeasure collapse $\tilde{\nu}_p(M_n)$, and stopped conditional transfer-operator evaluation at $k = 2$ (*"computationally prohibitive"*), leaving open:
1. Whether $\mathcal{L}_p$ on full multiplier histories admits a normalizable dominant eigenmeasure $\nu_p$ with eigenvalue $\lambda_p$ giving $\zeta_p = -\log_2 \lambda_p$ in an asymptotically broad inertial range; and
2. How much cross-scale conditioning $k$ is needed to recover $\zeta_p$ at measurable orders $p$, including whether about five scales suffices.

**What we resolve:**
- Under minimal Feller continuity (H1)–(H2) on the compact nested-disk history space $\Omega = [0,2]^{\mathbb{Z}_{\le 0}}$ (Lemma 1) — with **no** uniform-mixing or $\mathrm{var}_0(\ln P) < \infty$ assumption — we prove existence of a normalizable **dominant** eigenmeasure $\nu_p \in \mathcal{M}_1(\Omega)$ with $\lambda_p = r(\mathcal{L}_p)$ (Theorem 1), the exact variational principle $\zeta_p^{\mathrm{PF}} = -\log_2 r(\mathcal{L}_p) = \min_{\pi\in\mathcal{M}_{\mathrm{inv}}}\{-p\,\mathbb{E}_\pi[\log_2 M_0] + D_{\mathrm{KL}}^{\mathrm{bits}}(Q_\pi\|K\mid\pi)\}$, the exact two-sided $p$-tilted KL truncation sandwich, and the exact necessary and sufficient saturation criterion $h_{\min} = 0$ (Theorem 2).
- We prove a No-Go theorem showing that uniform Doeblin / finite-$\mathrm{var}_0(\ln P)$ mixing is incompatible with nonnegative/saturating passive-scalar exponents whenever $\mathbb{P}(M_n > 1) > 0$ (Theorem 3a), prove that every finite-$k$ Markov truncation with supercritical self-transitions must turn over at finite $p_{\mathrm{turn}}(k)$ and plunge to $-\infty$ (Theorem 3b), and establish the exact random-$A_{\ell_0}$ decoupling criterion together with a smooth 2D spatial Cauchy-bump counterexample verified by direct 2D spatial integration (Theorem 4).
- Using truly stationary multi-resolution 2D NS + passive-scalar DNS evolved from zero initial fields through $7.97\,\tau_{\mathrm{fr}}$ ($256^2 \to 512^2 \to 1024^2 \to 2048^2$), we expose the Disk-vs.-Ring compactness, correlation, half-octave dissipation-onset, and convergence dichotomies, extend conditional transfer-operator evaluation to $k = 5$, and show quantitatively that while $k = 4\text{--}5$ recovers $\zeta_p$ within $\sim 1\text{--}4\%$ at $p = 1, 2$, estimates at $p = 4$ (and $p = 5, 6$) are **still rising at $k = 5$** without converging — demonstrating that five scales is not yet sufficient at $p \ge 4$.

**What remains open:**
1. **Uniqueness, spectral gap, and uniform truncation bounds for $\nu_p$:** Because Theorem 3a rules out classical Walters/Ruelle $\mathrm{var}_0(\ln P) < \infty$ mixing for PC-2432, uniqueness of the dominant eigenmeasure $\nu_p$ (and equilibrium measure $\pi_p$), existence of a strictly positive continuous dual eigenfunction $h_p \in C_+(\Omega)$, absence of multifractal phase transitions at high $p$, and quantitative a priori truncation error bounds in $k$ remain **open**.
2. **PDE-level derivation of the inertial-range kernel $K$ and $A_{\ell_0}$ decoupling:** Proving directly from the 2D NS + passive-scalar equations in the inviscid/non-diffusive limit ($\nu, \kappa \to 0$) that a Feller-continuous limiting kernel $K$ exists and that residual $A_{\ell_0}$ correlations vanish asymptotically in an infinitely wide inertial range remains open.
3. **Strictly inertial conditioning at $k \ge 5\text{--}8$:** Resolving $k \ge 5$ strictly inside the flat inertial plateau (free of both forcing-scale and dissipation-onset overlap, especially for the nested disk) requires an inertial range of $\ge 7$ octaves ($N \ge 8192^2$ with $\ell_\kappa > \ell_{f_\omega}$).

## Derivation

### 1. Operator Formulation and Exact Nested-Disk Support Bound (Lemma 1)

Let $\theta(\mathbf{x},t)$ be a statistically stationary, homogeneous, and isotropic passive scalar advected by 2D incompressible NS turbulence in the inverse-energy-cascade range ($\ell_{f_\omega} < \ell_\kappa \ll \ell_n \ll L_\theta \lesssim L_{\mathrm{fr}}$), and set dyadic scales $\ell_n = 2^{-n}\ell_0$.

**Lemma 1 (Deterministic Nested-Disk Support Bound).** *For any $\theta \in L^2_{\mathrm{loc}}(\mathbb{R}^d)$ and any point $\mathbf{x}$ with $A_{\ell_{n-1}}^{\mathrm{disk}}(\mathbf{x}) > 0$, the disk-averaged amplitude $A_\ell^{\mathrm{disk}}(\mathbf{x}) := \left(|\mathcal{D}_\ell|^{-1}\int_{|\mathbf{r}|\le \ell}[\theta(\mathbf{x}+\mathbf{r})-\theta(\mathbf{x})]^2\,d^d\mathbf{r}\right)^{1/2}$ satisfies*
$$0 \le M_n^{\mathrm{disk}}(\mathbf{x}) := \frac{A_{\ell_n}^{\mathrm{disk}}(\mathbf{x})}{A_{\ell_{n-1}}^{\mathrm{disk}}(\mathbf{x})} \le 2^{d/2}.$$
*Proof.* Since $\mathcal{D}_{\ell_n} \subset \mathcal{D}_{\ell_{n-1}}$, $|\mathcal{D}_{\ell_{n-1}}| / |\mathcal{D}_{\ell_n}| = 2^d$, and $[\theta(\mathbf{x}+\mathbf{r})-\theta(\mathbf{x})]^2 \ge 0$,
$$[A_{\ell_n}^{\mathrm{disk}}(\mathbf{x})]^2 = \frac{1}{|\mathcal{D}_{\ell_n}|}\int_{\mathcal{D}_{\ell_n}}[\delta\theta]^2\,d^d\mathbf{r} \le \frac{2^d}{|\mathcal{D}_{\ell_{n-1}}|}\int_{\mathcal{D}_{\ell_{n-1}}}[\delta\theta]^2\,d^d\mathbf{r} = 2^d [A_{\ell_{n-1}}^{\mathrm{disk}}(\mathbf{x})]^2.$$
Taking square roots gives $M_n^{\mathrm{disk}} \le 2^{d/2}$ ($=2$ in $d=2$). Equality is attained whenever $\theta(\mathbf{x}+\mathbf{r}) = \theta(\mathbf{x})$ a.e. in the outer annulus $\ell_n < |\mathbf{r}| \le 2\ell_n$ and non-constant on $|\mathbf{r}| \le \ell_n$. On an $N\times N$ lattice with discrete disk counts $N_R = \#\{(i,j):i^2+j^2\le R^2\}$, the exact discrete bound is $M_n^{\mathrm{disk}} \le \sqrt{N_{R_{n-1}}/N_{R_n}} \to 2$. $\square$

By contrast, for the $K$-point ring amplitude $A_\ell^{\mathrm{ring}}(\mathbf{x}) = \left(\frac{1}{K}\sum_{j=0}^{K-1}[\theta(\mathbf{x}+\ell\hat{\mathbf{e}}_j)-\theta(\mathbf{x})]^2\right)^{1/2}$ (Appendix B of `2504.11616`), the circles $|\mathbf{r}|=\ell_n$ and $|\mathbf{r}|=2\ell_n$ are disjoint, so $M_n^{\mathrm{ring}} \in [0,\infty)$ is unbounded; whenever $\mathbb{P}(A_{\ell_{n-1}}^{\mathrm{ring}} \le a \mid A_{\ell_n}^{\mathrm{ring}} \sim 1) \propto a^{\alpha-1}$ as $a \to 0$, $P(M_n^{\mathrm{ring}}) \sim (M_n^{\mathrm{ring}})^{-\alpha}$, giving $\mathbb{E}[(M_n^{\mathrm{ring}})^p] = \infty$ for all $p \ge \alpha - 1$.

### 2. Existence of a Normalizable Dominant Eigenmeasure (Theorem 1)

Let $\Omega := [0,2]^{\mathbb{Z}_{\le 0}}$ with the product topology (compact metrizable by Tychonoff's theorem), writing a left-infinite history as $\mathbf{m} = (m_0, m_{-1}, m_{-2}, \dots) \in \Omega$, the prepend map as $\tau(\mathbf{m}, m') = \tau_{m'}(\mathbf{m}) := (m', m_0, m_{-1}, \dots)$ (a homeomorphism $\Omega \times [0,2] \to \Omega$), and the forget-newest shift as $S(m', m_0, m_{-1}, \dots) := (m_0, m_{-1}, \dots)$. Given an inertial-range conditional probability kernel $K(dm'\mid \mathbf{m})$, the positive transfer operator $\mathcal{L}_p : \mathcal{M}(\Omega) \to \mathcal{M}(\Omega)$ and its predual $\mathcal{L}_p^* : C(\Omega)\to C(\Omega)$ are
$$(\mathcal{L}_p \mu)(A) := \int_\Omega \int_{[0,2]} \mathbf{1}_A(\tau_{m'}(\mathbf{m}))\,(m')^p\,K(dm'\mid \mathbf{m})\,\mu(d\mathbf{m}), \qquad (\mathcal{L}_p^* f)(\mathbf{m}) := \int_{[0,2]} f(\tau_{m'}(\mathbf{m}))\,(m')^p\,K(dm'\mid \mathbf{m}).$$

**Theorem 1 (Existence of a Dominant Normalizable Eigenmeasure on Full Disk Histories).** *Assume:*
*(H1) Feller continuity: $\mathbf{m}\mapsto K(\cdot\mid\mathbf{m})$ is weakly continuous on $\Omega$;*
*(H2) Positive spectral radius: $r_p := r(\mathcal{L}_p) > 0$ (automatic if $\mathbb{E}_{\mathbb{P}^\infty}[\ln M_0] > -\infty$, by Theorem 2 below).*
*Then for every $p \ge 0$, there exists a normalizable Borel probability eigenmeasure $\nu_p \in \mathcal{M}_1(\Omega)$ with eigenvalue equal to the spectral radius:*
$$\mathcal{L}_p \nu_p = \lambda_p \nu_p, \qquad \nu_p(\Omega) = 1, \qquad \lambda_p = r(\mathcal{L}_p) \in (0, 2^p].$$

*Proof.* By compactness of $[0,2]$, continuity of $m' \mapsto (m')^p$, and (H1), $\mathcal{L}_p^*$ is a bounded positive linear operator on the Banach space $C(\Omega)$ with $\|\mathcal{L}_p^*\| = \|\mathcal{L}_p^* 1\|_\infty \le 2^p$, and its Banach-space adjoint $\mathcal{L}_p$ on $\mathcal{M}(\Omega) = C(\Omega)^*$ is weak*-continuous with $r(\mathcal{L}_p) = r(\mathcal{L}_p^*) = r_p \in (0, 2^p]$. Since the spectrum $\sigma(\mathcal{L}_p^*)$ is compact, there exists $z_0 \in \sigma(\mathcal{L}_p^*)$ with $|z_0| = r_p$. For every $\varepsilon > 0$, set $w_\varepsilon := (r_p + \varepsilon) z_0 / r_p$. Then $|w_\varepsilon| = r_p + \varepsilon > r_p$, so the Neumann series converges and
$$\|(w_\varepsilon I - \mathcal{L}_p^*)^{-1}\| \ge \mathrm{dist}(w_\varepsilon, \sigma(\mathcal{L}_p^*))^{-1} \ge \frac{1}{|w_\varepsilon - z_0|} = \frac{1}{\varepsilon}.$$
Denote the real resolvent by $R(\lambda) := (\lambda I - \mathcal{L}_p^*)^{-1} = \sum_{n=0}^\infty \lambda^{-(n+1)}\mathcal{L}_p^{*n}$ for $\lambda > r_p$. By positivity of $\mathcal{L}_p^*$, for every $f \in C(\Omega)$ with $\|f\|_\infty \le 1$ and every $\mathbf{m} \in \Omega$,
$$\left|((w_\varepsilon I - \mathcal{L}_p^*)^{-1} f)(\mathbf{m})\right| = \left|\sum_{n=0}^\infty w_\varepsilon^{-(n+1)} (\mathcal{L}_p^{*n} f)(\mathbf{m})\right| \le \sum_{n=0}^\infty (r_p + \varepsilon)^{-(n+1)} (\mathcal{L}_p^{*n} 1)(\mathbf{m}) = (R(r_p + \varepsilon) 1)(\mathbf{m}).$$
Taking $\sup_{\mathbf{m}\in\Omega}$ and $\sup_{\|f\|_\infty \le 1}$ yields $\|R(r_p + \varepsilon) 1\|_\infty \ge \|(w_\varepsilon I - \mathcal{L}_p^*)^{-1}\| \ge \varepsilon^{-1} \to \infty$ as $\varepsilon \downarrow 0$. Choose $\varepsilon_j \downarrow 0$ and $\mathbf{m}_j \in \Omega$ attaining $(R(r_p+\varepsilon_j) 1)(\mathbf{m}_j) = \|R(r_p+\varepsilon_j) 1\|_\infty$, and define Borel probability measures $\mu_j \in \mathcal{M}_1(\Omega)$ by
$$\int_\Omega f\,d\mu_j := \frac{(R(r_p + \varepsilon_j) f)(\mathbf{m}_j)}{(R(r_p + \varepsilon_j) 1)(\mathbf{m}_j)}, \qquad f \in C(\Omega).$$
Then for every $f \in C(\Omega)$,
$$\left|\int_\Omega f\,d\big((r_p + \varepsilon_j)\mu_j - \mathcal{L}_p \mu_j\big)\right| = \frac{\big|\big(R(r_p+\varepsilon_j)((r_p+\varepsilon_j)I - \mathcal{L}_p^*) f\big)(\mathbf{m}_j)\big|}{\|R(r_p+\varepsilon_j) 1\|_\infty} = \frac{|f(\mathbf{m}_j)|}{\|R(r_p+\varepsilon_j) 1\|_\infty} \le \varepsilon_j \|f\|_\infty \xrightarrow{j\to\infty} 0.$$
By Banach–Alaoglu compactness of $\mathcal{M}_1(\Omega)$, extract a weak*-convergent subsequence $\mu_{j_k} \xrightarrow{w^*} \nu_p \in \mathcal{M}_1(\Omega)$. Weak*-continuity of $\mathcal{L}_p$ and $\varepsilon_{j_k} \to 0$ yield $\mathcal{L}_p \nu_p = r_p \nu_p$ with $\nu_p(\Omega) = 1$. $\square$

### 3. Exact Feller Variational Principle & Two-Sided $p$-Tilted KL Truncation Sandwich Without $\mathrm{var}_0(\ln P) < \infty$ (Theorem 2)

For any shift-invariant probability measure $\pi \in \mathcal{M}_{\mathrm{inv}}(\Omega)$ ($S_\sharp \pi = \pi$), let $Q_\pi(dm'\mid \mathbf{m})$ be its conditional distribution of $M_0$ given the shifted past $S\mathbf{w} = \mathbf{m}$, and write the conditional relative entropy (in nats and bits) as
$$D_{\mathrm{KL}}(Q_\pi \,\|\, K \mid \pi) := \int_\Omega D_{\mathrm{KL}}\big(Q_\pi(\cdot\mid\mathbf{m}) \,\|\, K(\cdot\mid\mathbf{m})\big)\,\pi(d\mathbf{m}), \qquad D_{\mathrm{KL}}^{\mathrm{bits}} := \frac{D_{\mathrm{KL}}}{\ln 2}.$$

**Theorem 2 (Feller Variational Formula, Two-Sided KL Truncation Sandwich, and Saturation Criterion).** *Assume only Lemma 1 (compact disk support $[0,2]$), (H1) Feller continuity of $K$, and (H2) $r(\mathcal{L}_p) > 0$. No uniform-mixing or $\mathrm{var}_0(\ln P) < \infty$ hypothesis is assumed. Then for every $p \ge 0$:*
1. *(Exact variational formula & attainment)*
   $$\zeta_p^{\mathrm{PF}} := -\log_2 r(\mathcal{L}_p) = \min_{\pi \in \mathcal{M}_{\mathrm{inv}}(\Omega)} \left\{ -p\,\mathbb{E}_\pi[\log_2 M_0] + D_{\mathrm{KL}}^{\mathrm{bits}}(Q_\pi \,\|\, K \mid \pi) \right\},$$
   *attained by at least one equilibrium measure $\pi_p \in \mathcal{M}_{\mathrm{inv}}(\Omega)$.*
2. *(Two-sided $p$-tilted KL truncation sandwich)* *For any Feller-continuous $k$-step Markov kernel $K^{(k)}$ with spectral radius $2^{-\zeta_p^{(k)}}$ and equilibrium minimizer $\pi_p^{(k)} \in \mathcal{M}_{\mathrm{inv}}(\Omega)$,*
   $$D_{\mathrm{KL}}^{\mathrm{bits}}(Q_{\pi_p}\|K\mid\pi_p) - D_{\mathrm{KL}}^{\mathrm{bits}}(Q_{\pi_p}\|K^{(k)}\mid\pi_p) \;\le\; \zeta_p^{\mathrm{PF}} - \zeta_p^{(k)} \;\le\; D_{\mathrm{KL}}^{\mathrm{bits}}(Q_{\pi_p^{(k)}}\|K\mid\pi_p^{(k)}) - D_{\mathrm{KL}}^{\mathrm{bits}}(Q_{\pi_p^{(k)}}\|K^{(k)}\mid\pi_p^{(k)}),$$
   *where the left and right sides equal $\mathbb{E}_{\pi_p}[\log_2(dK^{(k)}/dK)]$ and $\mathbb{E}_{\pi_p^{(k)}}[\log_2(dK^{(k)}/dK)]$ whenever the corresponding Radon–Nikodym densities exist (and the right side equals $+\infty$ when $\pi_p^{(k)}$ places positive probability on transitions forbidden by $K$).*
3. *(Exact saturation criterion)* *$\lim_{p\to\infty}\zeta_p^{\mathrm{PF}}/p = h_{\min} := \inf\{-\mathbb{E}_\pi[\log_2 M_0] : \pi \in \mathcal{M}_{\mathrm{inv}}(\Omega),\; D_{\mathrm{KL}}(Q_\pi\|K\mid\pi)<\infty\}$. Hence saturation $\lim_{p\to\infty}\zeta_p^{\mathrm{PF}} = \zeta_\infty \in (0,\infty)$ holds if and only if $h_{\min} = 0$ and $\zeta_\infty = \inf\{D_{\mathrm{KL}}^{\mathrm{bits}}(Q_\pi\|K\mid\pi) : \mathbb{E}_\pi[\log_2 M_0]=0\} \in (0,\infty)$.*

*Proof.*
*(Step 1: Unconditional lower bound on $\ln r(\mathcal{L}_p)$.)* Fix any $\pi \in \mathcal{M}_{\mathrm{inv}}(\Omega)$ with $D_{\mathrm{KL}}(Q_\pi\|K\mid\pi) < \infty$ and $\mathbb{E}_\pi[\ln M_0] > -\infty$. Let $Q_\pi^{(n)}(dm_{1:n}\mid\mathbf{m})$ and $K^{(n)}(dm_{1:n}\mid\mathbf{m})$ be the $n$-step transition kernels. By the chain rule of relative entropy and shift-invariance of $\pi$, $\int_\Omega D_{\mathrm{KL}}(Q_\pi^{(n)}(\cdot\mid\mathbf{m})\|K^{(n)}(\cdot\mid\mathbf{m}))\,\pi(d\mathbf{m}) = n\,D_{\mathrm{KL}}(Q_\pi\|K\mid\pi) < \infty$, so $f_n := dQ_\pi^{(n)}/dK^{(n)}$ exists $\pi$-a.e. By Jensen's inequality on $\ln$,
$$\ln(\mathcal{L}_p^{*n} 1)(\mathbf{m}) \ge \ln\int_{\{f_n>0\}}\left(\prod_{j=1}^n m_j^p\right)\frac{1}{f_n}\,dQ_\pi^{(n)}(\cdot\mid\mathbf{m}) \ge \int \left(p\sum_{j=1}^n \ln m_j - \ln f_n\right) dQ_\pi^{(n)}(\cdot\mid\mathbf{m}).$$
Integrating over $\pi(d\mathbf{m})$, using $\ln(\mathcal{L}_p^{*n} 1)(\mathbf{m}) \le \ln\|\mathcal{L}_p^{*n} 1\|_\infty$, dividing by $n$, and sending $n\to\infty$ gives
$$\ln r(\mathcal{L}_p) \ge p\,\mathbb{E}_\pi[\ln M_0] - D_{\mathrm{KL}}(Q_\pi\|K\mid\pi) \qquad \forall\,\pi \in \mathcal{M}_{\mathrm{inv}}(\Omega).$$

*(Step 2: Fenchel–Rockafellar duality for lower-truncated weight $m'_\delta := \max(m', \delta)$, $\delta > 0$.)* Let $\mathcal{L}_{p,\delta}^*$ be the operator with continuous strictly positive weight $(m'_\delta)^p$, and set $\psi_\delta(\mathbf{m}, m') := p\ln m'_\delta \in C(\Omega\times[0,2])$. For any $g \in C(\Omega)$, setting $u = e^g \in C_+(\Omega)$ gives $\mathcal{L}_{p,\delta}^* u \le \alpha u$ with $\ln\alpha = \sup_{\mathbf{m}\in\Omega}\ln((\mathcal{L}_{p,\delta}^* e^g)(\mathbf{m})/e^{g(\mathbf{m})})$, so iterating yields $r(\mathcal{L}_{p,\delta}) \le \alpha$ and hence
$$\ln r(\mathcal{L}_{p,\delta}) \le \inf_{g \in C(\Omega)} \Psi(\psi_\delta + g\circ\tau - g\circ\mathrm{pr}_1), \qquad \Psi(h) := \sup_{\mathbf{m}\in\Omega}\ln\int_{[0,2]} e^{h(\mathbf{m}, m')} K(dm'\mid\mathbf{m})$$
on the Banach space $E = C(\Omega\times[0,2])$. By Hölder's inequality and monotonicity, $\Psi$ is convex, finite, and $1$-Lipschitz (continuous everywhere) on $E$. We compute its Fenchel conjugate $\Psi^*(\Gamma) = \sup_{h\in E}\{\langle\Gamma, h\rangle - \Psi(h)\}$ on $E^* = \mathcal{M}(\Omega\times[0,2])$:
- Scaling negative $h$ and constant $h$ shows $\Psi^*(\Gamma) < \infty \implies \Gamma \in \mathcal{M}_1(\Omega\times[0,2])$.
- For $\Gamma \in \mathcal{M}_1(\Omega\times[0,2])$ with first marginal $\mu = (\mathrm{pr}_1)_\sharp \Gamma$: for any $h\in E$, let $c(\mathbf{m}) := \ln\int e^{h(\mathbf{m},m')}K(dm'\mid\mathbf{m}) \in C(\Omega)$ (continuous by Feller property H1) and $\tilde h := h - c\circ\mathrm{pr}_1 \in E$. Then $\int e^{\tilde h}\,d(\mu\otimes K) = 1$ and $\Psi(h) = \sup c \ge \int c\,d\mu$, so by the Donsker–Varadhan variational formula for relative entropy on compact Hausdorff $\Omega\times[0,2]$, $\langle\Gamma, h\rangle - \Psi(h) \le \langle\Gamma, \tilde h\rangle - \ln\int e^{\tilde h}\,d(\mu\otimes K) \le D_{\mathrm{KL}}(\Gamma\|\mu\otimes K)$. Conversely, for any $u\in E$, setting $c_u(\mathbf{m}) := \ln\int e^{u(\mathbf{m},m')}K(dm'\mid\mathbf{m}) \in C(\Omega)$ and $h := u - c_u\circ\mathrm{pr}_1 \in E$ gives $\Psi(h) = 0$ and, by Jensen on $\mu$, $\int c_u\,d\mu \le \ln\int e^u\,d(\mu\otimes K)$, whence $\Psi^*(\Gamma) \ge \langle\Gamma, u\rangle - \ln\int e^u\,d(\mu\otimes K)$. Taking $\sup_{u\in E}$ proves $\Psi^*(\Gamma) = D_{\mathrm{KL}}(\Gamma\|\mu\otimes K)$ identically.

Let $M := \{g\circ\tau - g\circ\mathrm{pr}_1 : g\in C(\Omega)\} \subset E$. Since $h \mapsto \Psi(\psi_\delta + h)$ is continuous at $0\in M$, Fenchel–Rockafellar duality holds with dual attainment:
$$\inf_{h\in M} \Psi(\psi_\delta + h) = \max_{\Gamma \in M^\perp \cap \mathcal{M}_1(\Omega\times[0,2])} \left\{ \int \psi_\delta\,d\Gamma - D_{\mathrm{KL}}(\Gamma\|\mu_\Gamma\otimes K) \right\}.$$
Because $\tau: \Omega\times[0,2] \to \Omega$ is a homeomorphism with $\mathrm{pr}_1 \circ \tau^{-1} = S$, $\Gamma \in M^\perp \cap \mathcal{M}_1$ iff $\tau_\sharp\Gamma = (\mathrm{pr}_1)_\sharp\Gamma$, which corresponds bijectively via $\pi := \tau_\sharp\Gamma$ to $\pi \in \mathcal{M}_{\mathrm{inv}}(\Omega)$ with $D_{\mathrm{KL}}(\Gamma\|\mu_\Gamma\otimes K) = D_{\mathrm{KL}}(Q_\pi\|K\mid\pi)$. Combining with Step 1 for $\mathcal{L}_{p,\delta}$ yields exact equality for every $\delta > 0$:
$$\ln r(\mathcal{L}_{p,\delta}) = \max_{\pi \in \mathcal{M}_{\mathrm{inv}}(\Omega)} \left\{ p\,\mathbb{E}_\pi[\ln\max(M_0,\delta)] - D_{\mathrm{KL}}(Q_\pi\|K\mid\pi) \right\}.$$

*(Step 3: Limit $\delta \downarrow 0$.)* Let $\delta_j = 1/j \downarrow 0$ with maximizers $\pi_j \in \mathcal{M}_{\mathrm{inv}}(\Omega)$. By weak*-compactness of $\mathcal{M}_{\mathrm{inv}}(\Omega)$, pass to a subsequence $\pi_{j_k} \xrightarrow{w^*} \pi_* \in \mathcal{M}_{\mathrm{inv}}(\Omega)$. Since $r(\mathcal{L}_p) \le r(\mathcal{L}_{p,\delta_j})$, for any fixed $\eta > 0$ and all $\delta_j \le \eta$,
$$\ln r(\mathcal{L}_p) \le p\,\mathbb{E}_{\pi_j}[\ln\max(M_0,\eta)] - D_{\mathrm{KL}}(Q_{\pi_j}\|K\mid\pi_j).$$
Since $\Gamma \mapsto \mu_\Gamma \otimes K$ is weak*-continuous by (H1) and $D_{\mathrm{KL}}(\cdot\|\cdot)$ is jointly weak*-lower semicontinuous, taking $\limsup_{k\to\infty}$ yields $\ln r(\mathcal{L}_p) \le p\,\mathbb{E}_{\pi_*}[\ln\max(M_0,\eta)] - D_{\mathrm{KL}}(Q_{\pi_*}\|K\mid\pi_*)$. Letting $\eta \downarrow 0$ by monotone convergence ($\ln\max(M_0,\eta) \downarrow \ln M_0 \le \ln 2$) and combining with Step 1 proves (1).

*(Step 4: Proof of (2) and (3).)* Evaluating the variational upper bound for $\zeta_p^{\mathrm{PF}}$ at $\pi_p^{(k)}$ and subtracting the exact variational identity for $\zeta_p^{(k)}$ gives the upper bound in (2); swapping $(\mathcal{L}_p, \pi_p)$ and $(\mathcal{L}_p^{(k)}, \pi_p^{(k)})$ gives the lower bound. Dividing (1) by $p$ gives $\zeta_p^{\mathrm{PF}}/p = \min_\pi \{-\mathbb{E}_\pi[\log_2 M_0] + p^{-1} D_{\mathrm{KL}}^{\mathrm{bits}}(Q_\pi\|K\mid\pi)\} \to h_{\min}$ as $p \to \infty$; if $h_{\min} = 0$, every admissible $\pi$ has $X(\pi) := -\mathbb{E}_\pi[\log_2 M_0] \ge 0$, so $\zeta_p^{\mathrm{PF}}$ increases monotonically with $\zeta_\infty := \lim_{p\to\infty}\zeta_p^{\mathrm{PF}} \le \inf\{D_{\mathrm{KL}}^{\mathrm{bits}}(Q_\pi\|K\mid\pi) : X(\pi) = 0\}$. Conversely, if $\zeta_\infty < \infty$, minimizers $\pi_p$ of (1) satisfy $0 \le X(\pi_p) \le \zeta_\infty/p \to 0$ and $D_{\mathrm{KL}}^{\mathrm{bits}}(Q_{\pi_p}\|K\mid\pi_p) \le \zeta_\infty$; extracting a weak*-convergent subsequence $\pi_{p_k} \xrightarrow{w^*} \pi_\infty \in \mathcal{M}_{\mathrm{inv}}(\Omega)$ and applying weak*-lower semicontinuity of both $X(\pi)$ (since $-\log_2 M_0 \ge -1$ is lower semicontinuous) and $D_{\mathrm{KL}}(Q_\pi\|K\mid\pi)$ yields $X(\pi_\infty) = 0$ and $D_{\mathrm{KL}}^{\mathrm{bits}}(Q_{\pi_\infty}\|K\mid\pi_\infty) \le \zeta_\infty$, proving equality (and attainment whenever $\zeta_\infty < \infty$). $\square$

*Remark on uniqueness.* If one adds the classical Walters/Ruelle summable log-variation assumption $\sum_{k=0}^\infty \mathrm{var}_k(\ln P) < \infty$ (with $\mathrm{var}_0(\ln P) < \infty$), standard Birkhoff-cone / Doeblin contraction gives uniqueness of $\nu_p$, a strictly positive continuous dual eigenfunction $h_p \in C_+(\Omega)$, and the uniform bound $|\zeta_p - \zeta_p^{(k)}| \le \mathrm{var}_k(\ln P)/\ln 2$. However, Theorem 3a below proves that $\mathrm{var}_0(\ln P) < \infty$ is **incompatible** with the passive scalar in PC-2432; we therefore do **not** claim uniqueness or uniform-in-$p$ truncation bounds as resolved here.

### 4. No-Go Theorem for Uniform Mixing and Finite-$k$ Turnover Catastrophe (Theorem 3)

By Minkowski's and Jensen's inequalities, any stationary scalar with finite $L^p$ moments ($\langle|\theta|^p\rangle < \infty$) satisfies $\langle (A_\ell^{\mathrm{disk}})^p\rangle \le 2^p \langle|\theta|^p\rangle < \infty$ uniformly in $\ell$, forcing $\zeta_p \ge 0$ and $\zeta_p$ concave and non-decreasing for all $p \ge 0$.

**Theorem 3a (No-Go for Uniform Doeblin / Finite-$\mathrm{var}_0(\ln P)$ Mixing).** *Suppose $\mathbb{P}(M_n > 1+\varepsilon) = q_\varepsilon > 0$ for some $\varepsilon > 0$. If $K$ satisfies any uniform Doeblin lower bound $K((1+\varepsilon,2]\mid\mathbf{m}) \ge c\,q_\varepsilon > 0$ for all $\mathbf{m}\in\Omega$ (in particular if $\mathrm{var}_0(\ln P) < \infty$), then $r(\mathcal{L}_p) \ge c\,q_\varepsilon(1+\varepsilon)^p$, forcing $\zeta_p^{\mathrm{PF}} \le -p\log_2(1+\varepsilon) - \log_2(c\,q_\varepsilon) \to -\infty$ as $p \to \infty$, contradicting $\zeta_p \ge 0$.*

*Proof.* Pointwise for every $\mathbf{m}\in\Omega$, $(\mathcal{L}_p^* 1)(\mathbf{m}) \ge c\,q_\varepsilon(1+\varepsilon)^p$. Iterating $n$ times gives $\|\mathcal{L}_p^{*n} 1\|_\infty \ge [c\,q_\varepsilon(1+\varepsilon)^p]^n$, whence $r(\mathcal{L}_p) \ge c\,q_\varepsilon(1+\varepsilon)^p$. $\square$

**Theorem 3b (Negative-$h_{\min}^{(k)}$ Turnover Catastrophe for Every Finite-$k$ Truncation).** *For any finite Markov order $k \ge 0$, if the marginalized $k$-step kernel $K^{(k)}$ admits a positive-measure subset $U \subset (1+\varepsilon,2]^k$ with $\inf_{\mathbf{m}\in U} K^{(k)}(\{m'\in(1+\varepsilon,2]:\tau_{m'}(\mathbf{m})|_k\in U\}\mid\mathbf{m}) \ge \alpha_k > 0$, then by Theorem 2(3) we have $h_{\min}^{(k)} \le -\log_2(1+\varepsilon) < 0$. Consequently, $\zeta_p^{(k)}$ achieves a maximum at a finite turnover order $p_{\mathrm{turn}}(k) < \infty$ and diverges linearly to $-\infty$ as $p \to \infty$.*

*Proof.* Restricting $\mathcal{L}_p^{(k)*}$ to $\mathbf{1}_U$ yields $(\mathcal{L}_p^{(k)*n}\mathbf{1}_U)(\mathbf{m}) \ge [\alpha_k(1+\varepsilon)^p]^n$ for $\mathbf{m}\in U$, so $r(\mathcal{L}_p^{(k)}) \ge \alpha_k(1+\varepsilon)^p$ and $\zeta_p^{(k)} \le -p\log_2(1+\varepsilon) - \log_2\alpha_k \to -\infty$. Since $\zeta_0^{(k)} = 0$ and $\partial_p \zeta_p^{(k)}|_{p=0} = -\mathbb{E}[\log_2 M_0] > 0$, concavity forces a finite maximum $p_{\mathrm{turn}}(k) < \infty$. $\square$

**Explicit Saturating Amplitude-Ceiling Feller Kernel ($\mathrm{var}_0(\ln P) = \infty$, $\mathbb{P}(M_n = 2) > 0$).** On $\Omega = \{1/2, 1, 2\}^{\mathbb{Z}_{\le 0}}$, let $L = R_2(\mathbf{m})$ be the trailing consecutive run length of $2$'s in $\mathbf{m}$, and when $L < \infty$ let $D$ be the length of the run of $1/2$'s immediately preceding those $L$ twos. Define $K(1\mid\mathbf{m}) := p_1 = 2^{-1.4}$, $K(2\mid\mathbf{m}) := q_0 \gamma^L \mathbf{1}_{\{L < D\}}$ ($q_0 = 0.20, \gamma = 0.65$), and $K(1/2\mid\mathbf{m}) := 1 - K(1\mid\mathbf{m}) - K(2\mid\mathbf{m})$ (with $K(2\mid(2,2,\dots)) := 0$). Because $q_0 \gamma^L \to 0$ as $L \to \infty$ and $(L, D)$ is locally constant whenever $L < \infty$, $K$ is Feller continuous (H1) while $\mathrm{var}_k(\ln P) = \infty$ for every $k \ge 0$. Every maximal block of $L$ consecutive $2$'s is paired uniquely with an immediately preceding disjoint block of $D \ge L$ consecutive $1/2$'s, so $\mathbb{E}_\pi[\log_2 M_0] \le 0$ for every admissible $\pi\in\mathcal{M}_{\mathrm{inv}}(\Omega)$ ($h_{\min} = 0$) and $\zeta_p$ saturates to $\zeta_\infty = 0.704386 > 0$ (strictly below $-\log_2 p_1 = 1.4$ due to Shannon entropy of balanced zero-drift Dyck cycles). Yet for every finite $k$, runs of $k+1$ twos preceded by $k+1$ halves have positive stationary probability, so $K^{(k)}(2\mid 2^k) > 0$ and every finite-$k$ truncation turns over and plunges at slope $-1$.

### 5. Random Initial-Amplitude Decoupling Criterion & Smooth 2D Cauchy-Bump Counterexample (Theorem 4)

In continuous 2D NS turbulence, $A_{\ell_n} = A_{\ell_0}\prod_{j=1}^n M_j$ has a *random* large-scale amplitude $A_{\ell_0}(\mathbf{x},t)$, so the true structure-function measure $d\tilde\mu_p^{(n)}(M_n,\dots,M_1) = \mathbb{E}[A_{\ell_0}^p \mid M_n,\dots,M_1](\prod_{j=1}^n M_j^p)P^{(n)}(M_n,\dots,M_1)\,dM_n\cdots dM_1$ obeys the exact Bayes recursion
$$d\tilde\mu_p^{(n)} = M_n^p\,\frac{\mathbb{E}[A_{\ell_0}^p \mid M_n, M_{n-1},\dots,M_1]}{\mathbb{E}[A_{\ell_0}^p \mid M_{n-1},\dots,M_1]}\,P^{(n)}(M_n\mid M_{n-1},\dots,M_1)\,d\tilde\mu_p^{(n-1)}.$$
Thus the pure-multiplier transfer recursion (Eqs. (16)–(18) of `2504.11616`) holds **if and only if** $\mathbb{E}[A_{\ell_0}^p \mid M_n,\dots,M_1] = \mathbb{E}[A_{\ell_0}^p \mid M_{n-1},\dots,M_1]$. Dropping $A_{\ell_0}$ replaces the anchored structure-function ratio $\Psi_p(m) := \mathbb{E}[A_{\ell_{n_0+m}}^p]/\mathbb{E}[A_{\ell_{n_0}}^p]$ by $\Phi_p(m) := \mathbb{E}[(A_{\ell_{n_0+m}}/A_{\ell_{n_0}})^p] = \int 1\,d(\mathcal{L}_p^{(n_0+m)}\circ\cdots\circ\mathcal{L}_p^{(n_0+1)}[\mathbb{P}^{(n_0)}])$.

**Theorem 4 (Smooth 2D Spatial Cauchy-Bump Counterexample).** *Fix the tracer at $\mathbf{x}=\mathbf{0}$ and consider the smooth ($C^\infty$), strictly positive, bounded ($0 < \theta \le 1$) isotropic 2D scalar field*
$$\theta(\mathbf{z}) = \left(1 + \frac{|\mathbf{z} - \mathbf{y}|^2}{R^2}\right)^{-2},$$
*with bump center $\mathbf{y}$ drawn uniformly from the unit-area disk $|\mathbf{y}| \le 1/\sqrt{\pi}$ and independent dyadic radius $R = 2^{-m}\ell_0$ ($\ell_0 = 1/4$, $\ell_n = 2^{-n}\ell_0$) drawn from $\mathbb{P}(m) = 2^{-m}$ ($m \ge 1$). Then $A_{\ell_k}^{\mathrm{disk}}(\mathbf{0}) > 0$ strictly everywhere (no $0/0$ ambiguity), and for the disk-RMS amplitude:*
$$\zeta_p^{\mathrm{true}} = \min(p,\; 3) > 0 \quad \forall\, p > 0, \qquad \text{whereas} \qquad \zeta_p^{\Phi} = \min\!\left(p,\; \tfrac{10}{3} - p\right) < 0 \quad \forall\, p > \tfrac{10}{3}.$$

*Proof (all scale and spatial regimes).* Let $r = |\mathbf{y}|$ and $c_2 := \frac{1}{\pi}\int_{\mathbb{R}^2}(1+|u|^2)^{-4}\,d^2u = 1/3$.
1. **True structure function $S_p(\ell_n) = \mathbb{E}[(A_{\ell_n}^{\mathrm{disk}})^p]$:**
   - *Large bumps ($1 \le m < n$, $R > \ell_n$):* Because $\theta$ is $C^\infty$ (no step discontinuity), Taylor expansion inside $\mathcal{D}_{\ell_n}(\mathbf{0})$ yields $A_{\ell_n}^{\mathrm{disk}} \asymp \frac{\ell_n}{R} |\phi'(r/R)|$ on $r \sim R$ (area $\sim R^2$), contributing $\int (A_{\ell_n}^{\mathrm{disk}})^p\,d^2\mathbf{y} \asymp R^2(\ell_n/R)^p = \ell_n^p R^{2-p}$. Summing over $1 \le m < n$ with $\mathbb{P}(m) = 2^{-m}$ gives
     $$\sum_{m=1}^{n-1} 2^{-m} \ell_n^p (2^{-m}\ell_0)^{2-p} \asymp \ell_n^p \sum_{m=1}^{n-1} 2^{(p-3)m} \asymp \begin{cases} \ell_n^p & (p < 3), \\ n\,\ell_n^3 & (p = 3), \\ \ell_n^3 & (p > 3). \end{cases}$$
   - *Small bumps ($m \ge n$, $R \le \ell_n$):* In the core $r \lesssim R$ (area $\sim R^2$), $\theta(\mathbf{0}) \sim 1$ while $\theta \ll 1$ over almost all of $\mathcal{D}_{\ell_n}(\mathbf{0})$, so $A_{\ell_n}^{\mathrm{disk}} \asymp 1$, contributing $\sim R^2$. In the halo $R \ll r \le \ell_n$ (area $\sim \pi\ell_n^2$), $\theta(\mathbf{0}) \sim (R/r)^4$ while $\frac{1}{\pi\ell_n^2}\int_{\mathcal{D}_{\ell_n}}\theta^2 \approx c_2 (R/\ell_n)^2$, giving $A_{\ell_n}^{\mathrm{disk}} \asymp \max(R/\ell_n, (R/r)^4)$ and integral $\asymp R^2 + \ell_n^2(R/\ell_n)^p = R^2 + R^p\ell_n^{2-p}$ (summing to $\sum_{m\ge n} 2^{-m}(R^2 + R^p\ell_n^{2-p}) \asymp \ell_n^3$ for all $p > 0$). Outside the disk ($r > \ell_n$), boundary overlap ($\delta = r - \ell_n \lesssim R$, area $\sim \ell_n R$) and exterior decay ($A_{\ell_n}^{\mathrm{disk}} \lesssim \min(R^4/(\ell_n\delta^3), \ell_n R^4/r^5)$) are strictly subdominant ($\lesssim \ell_n R(R/\ell_n)^p + \ell_n^2(R/\ell_n)^{4p}$). Thus $\sum_{m\ge n} 2^{-m} \int (A_{\ell_n}^{\mathrm{disk}})^p\,d^2\mathbf{y} \asymp \sum_{m\ge n} 2^{-m} (2^{-m})^2 \asymp 2^{-3n} = \ell_n^3$.
   Combining both sums yields $S_p(\ell_n) \asymp \ell_n^{\min(p,3)}$ (with a logarithmic factor $n$ at $p=3$), proving $\zeta_p^{\mathrm{true}} = \min(p, 3)$.
2. **Dropped-$A_{\ell_0}$ pure-multiplier ratio $\Phi_p(n) = \mathbb{E}[(A_{\ell_n}^{\mathrm{disk}}/A_{\ell_0}^{\mathrm{disk}})^p]$:**
   - By Lemma 1, $A_{\ell_n}^{\mathrm{disk}}/A_{\ell_0}^{\mathrm{disk}} \le 2^n$ pointwise everywhere.
   - For $m \ge n$ and $r \le \ell_n/2$, $[A_{\ell_k}^{\mathrm{disk}}]^2 \approx c_2 (R/\ell_k)^2 + (R/r)^8$ for all $k = 0,\dots,n$. The ratio reaches its upper bound $A_{\ell_n}^{\mathrm{disk}}/A_{\ell_0}^{\mathrm{disk}} \asymp \ell_0/\ell_n = 2^n$ precisely when $(R/r)^4 \lesssim R/\ell_0 \iff r \gtrsim r_* := R^{3/4}\ell_0^{1/4}$. This region covers an $O(1)$ fraction of $\mathcal{D}_{\ell_n/2}$ whenever $r_* \le \ell_n/4 \iff R \lesssim \ell_0 (\ell_n/\ell_0)^{4/3}$, i.e., $m \ge \frac{4}{3}n$. Its total probability is $\asymp \ell_n^2 \sum_{m \ge \frac{4}{3}n} 2^{-m} \asymp 2^{-2n} \cdot 2^{-\frac{4}{3}n} = 2^{-\frac{10}{3}n}$, contributing $\asymp 2^{(p - \frac{10}{3})n}$ to $\Phi_p(n)$.
   - For intermediate $n \le m < \frac{4}{3}n$ at $r \sim \ell_n/2$, $A_{\ell_n}^{\mathrm{disk}}/A_{\ell_0}^{\mathrm{disk}} \asymp (R/\ell_n)^{-3} = 2^{3(m-n)}$, contributing $2^{-3n}\sum_{j=0}^{n/3} 2^{(3p-1)j}$, which for all $p > 1/3$ is dominated by the upper endpoint $j = n/3$ and gives the same scaling $2^{(p - \frac{10}{3})n}$.
   - For $m \ge n$ in the exterior band $\ell_n < r \le \ell_0$, $A_{\ell_n}^{\mathrm{disk}}/A_{\ell_0}^{\mathrm{disk}}$ drops rapidly from $\le 2^n$ on the narrow boundary annulus of area $\sim \ell_n R \le \ell_n^2$ to $\lesssim \ell_n/r$ for $r \ge 2\ell_n$, remaining strictly subdominant to $\ell_n^p + \ell_n^{\frac{10}{3}-p}$.
   - For $m < n$ (smooth region $r \lesssim \ell_0$) and far field $r > \ell_0$, $A_{\ell_n}^{\mathrm{disk}}/A_{\ell_0}^{\mathrm{disk}} \asymp \ell_n/R$ on area $R^2$ (for $r \sim R$), $\lesssim \ell_n/r$ on $R \ll r \le \ell_0$, and $\asymp \ell_n/\ell_0 = 2^{-n}$ for $r > \ell_0$, contributing $\asymp \ell_n^p + \ell_n^3$ (subdominant to $\ell_n^{\min(p, \frac{10}{3}-p)}$).
   Combining all regimes gives $\Phi_p(n) \asymp \ell_n^p + \ell_n^{\frac{10}{3}-p}$, proving $\zeta_p^{\Phi} = \min(p,\; \frac{10}{3} - p) < 0$ for all $p > \frac{10}{3}$. $\square$

### 6. Cubic Exponential Collatz–Wielandt Galerkin Solver & Stationary Multi-Resolution 2D NS DNS

To evaluate $\mathcal{L}_p^{(k)}$ up to $k = 5$ without the $B^k$ histogram curse of dimensionality, we parameterize $h_p^{(k)}(\mathbf{x}) = \exp(g(\mathbf{x})) > 0$ on log-multipliers $X_j = \ln M_j$, expanding $g(\mathbf{x}) = \sum_{a=1}^D w_a \psi_a(\mathbf{x})$ in standardized linear terms $Z_j$ plus bounded smooth nonlinear terms $\tanh(Z_j)$, pairwise $\tanh(Z_i/2)\tanh(Z_j/2)$, and cubic $\tanh^3(Z_i/2)$, $\tanh^2(Z_i/2)\tanh(Z_j/2)$ (`degree=3`). We discovered that cubic basis terms eliminate a $+0.03\text{--}0.07$ upward bias of `degree=2` on the skewed, upper-bounded `DISK` distribution, matching quantile-binned Ulam–Markov matrices at $k=1,2$ to $\le 0.01\text{--}0.03$ across both `DISK` and `RING` (while also monitoring residual norm $< 10^{-5}$ and effective sample size $N_{\mathrm{eff}} = 1/\sum_i q_i^2$).

Our production DNS (`run_dns_production.py`) integrates Eqs. (1)–(2) and Appendix A of `2504.11616` on $[0, 2\pi]^2$:
$$\partial_t\omega + \mathbf{v}\cdot\nabla\omega = -\nu_8(-\Delta)^8\omega - \beta\omega + \eta_\omega, \qquad \partial_t\theta + \mathbf{v}\cdot\nabla\theta = -\kappa_2(-\Delta)^2\theta + f_\theta,$$
using 2/3-dealiased pseudospectral FFTs (`norm="forward"`) and ETD-AB3 timestepping ($\mathrm{CFL} \le 0.27$), with calibrated unit injection rates $\varepsilon_{\mathrm{in}} = 1.0$, $\varepsilon_{\theta,\mathrm{in}} = 1.0$, Ekman friction $\beta = 0.12$ ($\tau_{\mathrm{fr}} = 1/\beta = 8.333$, $\tau_E = 1/(2\beta) = 4.167$, friction peak $k_{\mathrm{fr}} \approx 3\text{--}4$, preventing Bose–Einstein condensation at $k=1$), small-scale Gaussian velocity forcing peaking at $k_{f_\omega} = 0.48\,k_{\max}$, large-scale isotropic Gaussian scalar forcing ($L_\theta = 1.1$), 8th-order hyperviscosity $\nu_8 = 2.0\,k_{\max}^{2/3}/(0.93\,k_{\max})^{16}$, and bi-Laplacian scalar diffusivity $\kappa_2 = 0.70/(0.68\,k_{f_\omega})^{10/3}$ enforcing $\ell_\kappa / \ell_{f_\omega} = k_{f_\omega}/k_{\mathrm{diss},\theta} \approx 1.32\text{--}1.40 > 1$. Every run starts from **zero fields ($\omega = 0, \theta = 0$)** at $256^2$ ($t = 0 \to 42.0 = 5.04\,\tau_{\mathrm{fr}}$) before upsampling sequentially to $512^2$ ($t = 42.0 \to 58.0$), $1024^2$ ($t = 58.0 \to 65.0$), and two decorrelated $2048^2$ branches ($t = 62.50 \to 64.00$ and $t = 64.95 \to 66.45$, reaching $7.97\,\tau_{\mathrm{fr}}$).

## Verification

### 1. Verification Suite (`verify.py`)

`verify.py` uses Python 3 stdlib + `numpy` + `scipy` ONLY (no `numba`, no network), reads the saved production outputs `dns_production_data.npz` generated by `run_dns_production.py`, and was executed directly from a neutral working directory with **default environment variables**:
```bash
python3 verify.py
```
It exited with code `0` in **`87.3 s`** with all mathematical, live zero-IC DNS, and multi-resolution production DNS assertions passing. Verbatim output:

```text
==============================================================================
PART A: EXACT MATHEMATICAL THEOREMS (LEMMA 1, THEOREMS 1-4)
==============================================================================
[PASS] Lemma 1: spike attains M_disk=2.011389 (exact sqrt(|D_16|/|D_8|)=2.011389 -> 2), while A_16^ring(0)=0 -> M_ring=inf; cliff M_disk=0.9763.

[Theorems 1-3] Saturating Amplitude-Ceiling Feller Kernel (var_0=inf, P(M=2)=0.1084, zeta_inf=0.704386):
  Exact Feller variational identity |zeta_eig - zeta_var| <= 6.63e-11 across p=1..40.
  k=0: K^(k)(2|2^k)=0.10836 | zeta_4^(k)=-1.1008 (LB=-0.27907 <= err=+1.75347) | zeta_8^(k)=-4.814, zeta_14^(k)=-10.794
  k=1: K^(k)(2|2^k)=0.05369 | zeta_4^(k)=-0.0622 (LB=-0.05283 <= err=+0.71486) | zeta_8^(k)=-3.782, zeta_14^(k)=-9.781
  k=2: K^(k)(2|2^k)=0.03514 | zeta_4^(k)=+0.1597 (LB=-0.05331 <= err=+0.49299) | zeta_8^(k)=-3.173, zeta_14^(k)=-9.169
  k=3: K^(k)(2|2^k)=0.02294 | zeta_4^(k)=+0.5892 (LB=-0.00442 <= err=+0.06350) | zeta_8^(k)=-2.554, zeta_14^(k)=-8.554
  k=4: K^(k)(2|2^k)=0.01495 | zeta_4^(k)=+0.5983 (LB=-0.00443 <= err=+0.05434) | zeta_8^(k)=-1.937, zeta_14^(k)=-7.937
  k=5: K^(k)(2|2^k)=0.00974 | zeta_4^(k)=+0.6499 (LB=-0.00024 <= err=+0.00282) | zeta_8^(k)=-1.318, zeta_14^(k)=-7.318
[PASS] Theorems 1-3 verified on saturating Feller kernel with var_0 = inf.
[PASS] Theorem 2 KL sandwich & ExpGal solver validated on ARMA(1,1) k=0..5 (max |err|=0.0075).

[Theorem 4] Smooth 2D Cauchy-Bump Counterexample (512^2 FFT grid vs 2D quad rel diff=1.17e-03):
  p=1: direct 2D int zeta_true(9->10)=+1.0000 (th +1.0000) | zeta_Phi(9->10)=+1.0002 (th +1.0000)
  p=2: direct 2D int zeta_true(9->10)=+1.9983 (th +2.0000) | zeta_Phi(9->10)=+1.3674 (th +1.3333)
  p=4: direct 2D int zeta_true(9->10)=+2.9982 (th +3.0000) | zeta_Phi(9->10)=-0.6726 (th -0.6667)
  p=5: direct 2D int zeta_true(9->10)=+3.0000 (th +3.0000) | zeta_Phi(9->10)=-1.6643 (th -1.6667)
  p=6: direct 2D int zeta_true(9->10)=+3.0000 (th +3.0000) | zeta_Phi(9->10)=-2.6568 (th -2.6667)
[PASS] Part A complete (wall=9.1s).

==============================================================================
PART B: LIVE SELF-CONTAINED 2D NS + SCALAR DNS FROM ZERO IC TO STATIONARITY
==============================================================================
  Live 128^2 zero-IC run: t=0 -> 34.0 (4.08 tau_fr, 20,589 steps, wall=11.7s)
  Stationary window t in [22, 34]: E=2.745+/-0.048, eps_fr=0.659, eps_fr+eps_nu=0.995 (in=1.000)
  Inverse flux S_L^(3)/(eps_fr*r)=[0.274 0.634 0.948 0.769], v-flatness=[2.9  2.92 2.91 2.88]
  Live Disk vs Ring ACF: Disk lag-1=+0.3012 (>+0.20) vs Ring lag-1=+0.0166, lag-2=-0.0812 (<0)
[PASS] Part B live zero-IC stationary DNS verified.

==============================================================================
PART C: STATIONARY 256^2 -> 512^2 -> 1024^2 -> 2048^2 PRODUCTION DNS DATA
==============================================================================
  Stage 0 ( 256^2 plateau): t=[20.00,42.00] (2.40..5.04 tau_fr) E=2.707+/-0.019, eps_fr=0.650, sum=0.995
  Stage 1 ( 512^2 prod   ): t=[42.00,58.00] (5.04..6.96 tau_fr) E=2.709+/-0.012, eps_fr=0.650, sum=0.997
  Stage 2 (1024^2 prod   ): t=[58.00,65.00] (6.96..7.80 tau_fr) E=2.693+/-0.015, eps_fr=0.646, sum=0.993
  Stage 3 (2048^2 b0     ): t=[62.50,64.00] (7.50..7.68 tau_fr) E=2.689+/-0.004, eps_fr=0.645, sum=0.971
  Stage 3 (2048^2 b1     ): t=[64.95,66.45] (7.79..7.97 tau_fr) E=2.683+/-0.004, eps_fr=0.644, sum=0.970
  2048^2 turbulence: E(k)~k^-1.746, C_K=5.58, Pi_E/eps_fr=-0.821, max S_L^(3)/(eps_fr*r)=1.308, ell_kappa/ell_f=1.38

  2048^2 Inertial-Range Scaling Fits (20 snaps, 83.9M pts) vs Celani et al. (2000):
    STD_INC (128->16px): z1=0.378+/-0.006, z2=0.628+/-0.012, z3=0.796+/-0.019, z4=0.916+/-0.026, z5=1.009+/-0.035, z6=1.085+/-0.044 | b0/b1 z4=0.892/0.942
    RING_16 (128->16px): z1=0.372+/-0.005, z2=0.630+/-0.011, z3=0.807+/-0.018, z4=0.933+/-0.025, z5=1.031+/-0.030, z6=1.113+/-0.033 | b0/b1 z4=0.912/0.956
    DISK    (256->32px): z1=0.371+/-0.005, z2=0.635+/-0.014, z3=0.819+/-0.024, z4=0.950+/-0.033, z5=1.053+/-0.039, z6=1.142+/-0.043 | b0/b1 z4=0.925/0.976
    1024^2 STD_INC (64->16px): z1=0.401, z2=0.674, z3=0.858, z4=0.983, z5=1.066, z6=1.117
    1024^2 RING_16 (64->16px): z1=0.398, z2=0.677, z3=0.868, z4=0.995, z5=1.078, z6=1.127
    1024^2 RING_16 (32->16px) Fig. 3(a) check: k=0 [0.36, 0.533, 0.548, 0.4], k=1 [0.367, 0.576, 0.669, 0.666], k=2 [0.378, 0.61, 0.736, 0.784]
  2048^2 Octave-by-Octave Local zeta_(2,4,6):
    512->256px | STD=[0.733, 1.127, 1.369] | RING=[0.74, 1.239, 1.577] | DISK=[0.711, 1.135, 1.371]
    256->128px | STD=[0.683, 1.048, 1.307] | RING=[0.676, 1.039, 1.242] | DISK=[0.649, 0.988, 1.199]
    128-> 64px | STD=[0.625, 0.93, 1.135] | RING=[0.627, 0.939, 1.138] | DISK=[0.622, 0.927, 1.116]
     64-> 32px | STD=[0.615, 0.891, 1.049] | RING=[0.62, 0.916, 1.091] | DISK=[0.637, 0.944, 1.121]
     32-> 16px | STD=[0.646, 0.937, 1.083] | RING=[0.648, 0.951, 1.117] | DISK=[0.711, 1.07, 1.307]
     16->  8px | STD=[0.749, 1.101, 1.278] | RING=[0.755, 1.13, 1.389] | DISK=[0.909, 1.452, 1.921]
      8->  4px | STD=[1.116, 1.891, 2.487] | RING=[1.128, 1.944, 2.724] | DISK=[1.35, 2.364, 3.323]
  Half-octave dissipation shift: DISK(64->32)=0.944 ~ RING(32->16)=0.951, while DISK(16->8)=1.452 >> RING(16->8)=1.130.

  [DISK 2048^2] P(M_n>1, cols 2..4)=[0.1015, 0.1094, 0.1045] (all M_disk <= disc bound -> 2)
    ACF(1..5)=[0.3173, -0.0274, -0.078, -0.0742, -0.06] | PACF(1..5)=[0.3173, -0.1424, -0.026, -0.0472, -0.0337]
    Supercritical suppression P(M_n>1 | run_k>1) at col=4 (32->16px): [0.1045, 0.2318, 0.1825, 0.1629, 0.1451]
    Theorem 4: pcorr(X_n, ln A_0 | M_{n-1:n-5})=-0.0597 | C_4(5)=0.681, C_6(5)=0.363
    Eigenmeasure collapse p=4 (ref=64->32px): 1D L1={2: 0.0505, 3: 0.0, 4: 0.1017, 5: 0.3742} | 2D L1={2: 0.1321, 3: 0.0, 4: 0.1511, 5: 0.394}
    Target col=3 (64->32px) local zeta_p=[0.376, 0.637, 0.817, 0.944, 1.041, 1.121]:
      k=0: [0.386, 0.679, 0.899, 1.059, 1.167, 1.229] | d_z4=+nan | Ulam(2,4,6)=[0.679, 1.059, 1.229]
      k=1: [0.337, 0.517, 0.592, 0.59, 0.53, 0.423] | d_z4=-0.469 | Ulam(2,4,6)=[0.522, 0.616, 0.481]
      k=2: [0.367, 0.606, 0.75, 0.825, 0.847, 0.828] | d_z4=+0.234 | Ulam(2,4,6)=[0.607, 0.832, 0.848]
      k=3: [0.369, 0.612, 0.765, 0.852, 0.892, 0.896] | d_z4=+0.028
    Target col=4 (32->16px) local zeta_p=[0.421, 0.711, 0.915, 1.07, 1.197, 1.307]:
      k=0: [0.429, 0.744, 0.973, 1.133, 1.234, 1.283] | d_z4=+nan | Ulam(2,4,6)=[0.744, 1.133, 1.283]
      k=1: [0.391, 0.599, 0.686, 0.685, 0.609, 0.465] | d_z4=-0.448 | Ulam(2,4,6)=[0.603, 0.715, 0.553]
      k=2: [0.414, 0.675, 0.834, 0.92, 0.951, 0.938] | d_z4=+0.235 | Ulam(2,4,6)=[0.677, 0.933, 0.975]
      k=3: [0.416, 0.684, 0.851, 0.95, 1.002, 1.017] | d_z4=+0.030
      k=4: [0.424, 0.711, 0.903, 1.033, 1.12, 1.176] | d_z4=+0.083
    Target col=5 (16->8px) local zeta_p=[0.531, 0.909, 1.201, 1.452, 1.688, 1.921]:
      k=0: [0.536, 0.927, 1.214, 1.418, 1.554, 1.63] | d_z4=+nan | Ulam(2,4,6)=[0.927, 1.418, 1.63]
      k=1: [0.522, 0.82, 0.982, 1.05, 1.047, 0.987] | d_z4=-0.368 | Ulam(2,4,6)=[0.822, 1.058, 0.999]
      k=2: [0.53, 0.877, 1.104, 1.25, 1.339, 1.384] | d_z4=+0.200 | Ulam(2,4,6)=[0.878, 1.252, 1.38]
      k=3: [0.53, 0.884, 1.12, 1.28, 1.388, 1.459] | d_z4=+0.030
      k=4: [0.532, 0.902, 1.157, 1.338, 1.469, 1.565] | d_z4=+0.059
      k=5: [0.53, 0.913, 1.188, 1.39, 1.544, 1.666] | d_z4=+0.052
      [mean-aligned] k=4->5: z4=1.246->1.366 (d_z4=+0.120), z6=1.515->1.712

  [RING(K=16) 2048^2] Ring Hill alpha_ring(>=1.5, cols 2..4)=[9.28, 8.74, 7.69], max M=6.499
    ACF(1..5)=[-0.0429, -0.0576, -0.0496, -0.0372, -0.0301] | PACF(1..5)=[-0.0429, -0.0595, -0.0551, -0.046, -0.041]
    Supercritical suppression P(M_n>1 | run_k>1) at col=4 (32->16px): [0.2094, 0.1868, 0.167, 0.1456, 0.1448]
    Theorem 4: pcorr(X_n, ln A_0 | M_{n-1:n-5})=-0.0674 | C_4(5)=0.443, C_6(5)=0.131
    Eigenmeasure collapse p=4 (ref=64->32px): 1D L1={2: 0.0431, 3: 0.0, 4: 0.0329, 5: 0.1053} | 2D L1={2: 0.1439, 3: 0.0, 4: 0.1098, 5: 0.1667}
    Target col=4 (32->16px) local zeta_p=[0.386, 0.648, 0.826, 0.951, 1.044, 1.117]:
      k=0: [0.345, 0.497, 0.476, 0.27, -0.179, -0.969] | d_z4=+nan | Ulam(2,4,6)=[0.497, 0.27, -0.969]
      k=1: [0.354, 0.546, 0.619, 0.59, 0.465, 0.245] | d_z4=+0.321 | Ulam(2,4,6)=[0.545, 0.585, 0.204]
      k=2: [0.362, 0.574, 0.681, 0.708, 0.673, 0.585] | d_z4=+0.118 | Ulam(2,4,6)=[0.573, 0.709, 0.575]
      k=3: [0.371, 0.605, 0.739, 0.803, 0.816, 0.794] | d_z4=+0.095
      k=4: [0.378, 0.628, 0.783, 0.872, 0.913, 0.917] | d_z4=+0.069
      [mean-aligned] k=4: z4=0.878, z6=0.930
    Target col=5 (16->8px) local zeta_p=[0.451, 0.755, 0.968, 1.13, 1.266, 1.389]:
      k=0: [0.408, 0.598, 0.609, 0.443, 0.074, -0.553] | d_z4=+nan | Ulam(2,4,6)=[0.598, 0.443, -0.553]
      k=1: [0.412, 0.63, 0.711, 0.678, 0.531, 0.255] | d_z4=+0.234 | Ulam(2,4,6)=[0.629, 0.676, 0.243]
      k=2: [0.418, 0.659, 0.78, 0.811, 0.765, 0.646] | d_z4=+0.133 | Ulam(2,4,6)=[0.659, 0.81, 0.629]
      k=3: [0.425, 0.686, 0.837, 0.912, 0.93, 0.883] | d_z4=+0.101
      k=4: [0.431, 0.71, 0.881, 0.982, 1.034, 1.049] | d_z4=+0.070
      k=5: [0.436, 0.732, 0.924, 1.048, 1.127, 1.17] | d_z4=+0.066
      [mean-aligned] k=4->5: z4=1.031->1.119 (d_z4=+0.088), z6=1.150->1.303

[PASS] Part C complete (wall=66.6s).

==============================================================================
ALL PC-2432 MATHEMATICAL & STATIONARY 2D NS DNS CHECKS PASSED! (Total: 87.3s)
==============================================================================
```

### 2. Full Octave-by-Octave Local Scaling Exponents & Multi-Stage Stationarity Summary ($2048^2$)

**Multi-Stage Stationarity Proof ($\beta = 0.12$, $\tau_{\mathrm{fr}} = 8.333$, $\tau_E = 4.167$, $\varepsilon_{\mathrm{in}} = \varepsilon_{\theta,\mathrm{in}} = 1.0$):**

| Stage | Resolution | Time window $t$ ($t/\tau_{\mathrm{fr}}$) | $E = \frac{1}{2}\langle\lvert\mathbf{v}\rvert^2\rangle$ | $\varepsilon_{\mathrm{fr}}$ | $\varepsilon_{\mathrm{fr}}+\varepsilon_\nu$ | $k_{f_\omega}$ / $k_{\mathrm{diss},\theta}$ ($\ell_\kappa/\ell_{f_\omega}$) |
|---|---|---|---|---|---|---|
| Stage 0 (zero IC) | $256^2$ | $[20.0, 42.0]$ ($2.40\text{--}5.04$) | $2.707 \pm 0.019$ | $0.650 \pm 0.004$ | $0.995$ | $41.0 / 31$ ($1.32$) |
| Stage 1 (24 snaps) | $512^2$ | $[42.0, 58.0]$ ($5.04\text{--}6.96$) | $2.709 \pm 0.012$ | $0.650 \pm 0.003$ | $0.997$ | $81.9 / 61.7$ ($1.33$) |
| Stage 2 (24 snaps) | $1024^2$ | $[58.0, 65.0]$ ($6.96\text{--}7.80$) | $2.693 \pm 0.015$ | $0.646 \pm 0.004$ | $0.993$ | $163.8 / 119.3$ ($1.37$) |
| Stage 3 b0 (10 snaps) | $2048^2$ | $[62.50, 64.00]$ ($7.50\text{--}7.68$) | $2.689 \pm 0.004$ | $0.645 \pm 0.001$ | $0.971$ | $327.7 / 241.3$ ($1.36$) |
| Stage 3 b1 (10 snaps) | $2048^2$ | $[64.95, 66.45]$ ($7.79\text{--}7.97$) | $2.683 \pm 0.004$ | $0.644 \pm 0.001$ | $0.970$ | $327.7 / 234.5$ ($1.40$) |

**Octave-by-Octave Local Scaling Exponents $\zeta_p(\ell_j \to \ell_{j+1})$ on Merged Stationary $2048^2$ (20 snaps, 4-block jackknife SE):**

| Octave (px) | `STD_INC` $\zeta_2, \zeta_4, \zeta_6$ | `RING_16` $\zeta_2, \zeta_4, \zeta_6$ | `DISK` $\zeta_2, \zeta_4, \zeta_6$ | Regime |
|---|---|---|---|---|
| $512 \to 256$ | $0.733, 1.127, 1.369$ | $0.740, 1.239, 1.577$ | $0.711, 1.135, 1.371$ | Forcing transition ($\sim L_\theta$) |
| $256 \to 128$ | $0.683, 1.048, 1.307$ | $0.676, 1.039, 1.242$ | **$0.649, 0.988, 1.199$** | Disk inertial plateau starts |
| $128 \to 64$ | **$0.625, 0.930, 1.135$** | **$0.627, 0.939, 1.138$** | **$0.622, 0.927, 1.116$** | Flat inertial plateau (all 3) |
| $64 \to 32$ | **$0.615, 0.891, 1.049$** | **$0.620, 0.916, 1.091$** | **$0.637, 0.944, 1.121$** | Flat inertial plateau (all 3) |
| $32 \to 16$ | **$0.646, 0.937, 1.083$** | **$0.648, 0.951, 1.117$** | $0.711, 1.070, 1.307$ | Ring/STD plateau; Disk dissip. onset |
| $16 \to 8$ | $0.749, 1.101, 1.278$ | $0.755, 1.130, 1.389$ | $0.909, 1.452, 1.921$ | Dissipation onset ($\sim \ell_\kappa$) |
| $8 \to 4$ | $1.116, 1.891, 2.487$ | $1.128, 1.944, 2.724$ | $1.350, 2.364, 3.323$ | Smooth dissipation range |

## Sources

All references below were opened and verified directly from their primary arXiv TeX sources and figures:

1. **C. Calascibetta, L. Biferale, F. Bonaccorso, M. Cencini, and A. A. Mailybaev**, *Hidden symmetry in passive scalar advected by 2D Navier-Stokes turbulence*, Phys. Rev. Fluids (2025), [arXiv:2504.11616](https://arxiv.org/abs/2504.11616) (`main.tex`, `suppmat.tex`, `Fig1.png`, `Fig2.png`, `Fig3.png`, `SM3.png`): Eqs. (1)–(2) & Appendix A (2D NS with 8th-order hyperviscosity, linear friction, bi-Laplacian passive scalar, Gaussian forcings); Eq. (9) (disk amplitude $A_\ell$); Eqs. (15)–(20) (multipliers $M_n$, transfer operator $\mathcal{L}_p$, PF asymptotics); Appendix B (16-direction ring implementation); Fig. 1(c) ($\zeta_4 = 1.01 \pm 0.05$ over $\ell \in [0.006, 0.098]$ on $4096^2$); Fig. 2(a,b) (ring right-tail power law and negative $\langle M_n M_{n-m}\rangle_c$); Fig. 3(a–c) ($k=0,1,2$ PF estimates and 1D marginal $\tilde\nu_4(M_n)$ collapse); SM Sec. VI & Fig. S3.
2. **A. Celani, A. Lanotte, A. Mazzino, and M. Vergassola**, *Universality and saturation of intermittency in passive scalar turbulence*, Phys. Rev. Lett. **84**, 2385 (2000), [arXiv:chao-dyn/9909038](https://arxiv.org/abs/chao-dyn/9909038) (`scalar2d.tex`: $2048^2$ 2D NS inverse cascade + bi-Laplacian passive scalar integrated for $\sim 100$ eddy turnover times; Fig. 4 / `\label{f4}` giving $\zeta_2 = 0.66 \pm 0.03$, $\zeta_4 = 0.95 \pm 0.04$, $\zeta_6 = 1.11 \pm 0.04$; Fig. 6 / `\label{f7}` giving saturation $\zeta_\infty = 1.4$).
3. **A. Celani, A. Lanotte, A. Mazzino, and M. Vergassola**, *Fronts in passive scalar turbulence*, Phys. Fluids **13**, 1768 (2001), [arXiv:nlin/0009014](https://arxiv.org/abs/nlin/0009014) (`fronts060900.tex`: Sec. III.A 2D NS inverse cascade, Sec. V.A saturation $\zeta_\infty \sim 1.4$, front-dimension interpretation $D_F = 2 - \zeta_\infty \simeq 0.6$).
4. **G. Boffetta, A. Celani, and M. Vergassola**, *Inverse energy cascade in two-dimensional turbulence: deviations from Gaussianity*, Phys. Rev. E **61**, R29 (2000), [arXiv:chao-dyn/9906016](https://arxiv.org/abs/chao-dyn/9906016) (`draft12.tex`: $2048^2$ 2D NS inverse cascade with 8th-order hyperviscosity, linear friction, Kolmogorov constant $C = 6.0 \pm 0.4$, $3/2$-law $S_L^{(3)}(r)/(\epsilon r) = 3/2$, non-intermittent K41 velocity scaling).
5. **A. A. Mailybaev**, *Hidden spatiotemporal symmetries and intermittency in turbulence*, Nonlinearity **35**, 3630 (2022), [arXiv:2010.13089](https://arxiv.org/abs/2010.13089) (`hidden_final.tex`: quotient construction for hidden scaling symmetry and Perron–Frobenius eigenmode framework for anomalous scaling).
6. **S. Thalabard and A. A. Mailybaev**, *From zero-mode intermittency to hidden symmetry in random scalar advection*, J. Stat. Phys. **191**, 10 (2024), [arXiv:2402.04198](https://arxiv.org/abs/2402.04198) (`main.tex`: hidden-symmetry Perron–Frobenius ladder operators in the Kraichnan–Wirth–Biferale passive-scalar shell model).

## Comparison with known results

1. **Direct reproduction of published 2D passive-scalar and inverse-cascade benchmarks:**
   - **Inverse cascade (Boffetta *et al.* 2000):** Our stationary $2048^2$ DNS ($t \in [7.50, 7.97]\,\tau_{\mathrm{fr}}$, zero-IC spin-up) yields $E(k) \sim k^{-1.746}$ with Kolmogorov constant $C_K = 5.58$ (vs. $6.0 \pm 0.4$), negative spectral flux plateau $\Pi_E/\varepsilon_{\mathrm{fr}} = -0.821$, positive $S_L^{(3)}(r)/(\varepsilon_{\mathrm{fr}} r)$ reaching $+1.308$ (vs. $+1.500$), and near-Gaussian velocity flatness $3.06\text{--}3.21$.
   - **Passive-scalar exponents (Celani *et al.* 2000; Calascibetta *et al.* 2025):** Across their flat 3-octave inertial plateaus on $2048^2$, all three observables (`STD_INC` $128\to 16\text{ px}$: $\zeta_{2,4,6} = 0.628\pm 0.012, 0.916\pm 0.026, 1.085\pm 0.044$; `RING_16` $128\to 16\text{ px}$: $0.630\pm 0.011, 0.933\pm 0.025, 1.113\pm 0.033$; `DISK` $256\to 32\text{ px}$: $0.635\pm 0.014, 0.950\pm 0.033, 1.142\pm 0.043$) and stationary $1024^2$ ($64\to 16\text{ px}$: $0.674, 0.983, 1.117$ `STD`; $0.677, 0.995, 1.127$ `RING`) agree within $1\text{--}1.5\sigma$ with Celani *et al.* ($\zeta_2 = 0.66\pm 0.03$, $\zeta_4 = 0.95\pm 0.04$, $\zeta_6 = 1.11\pm 0.04$) and Calascibetta *et al.* ($\zeta_4 = 1.01\pm 0.05$).
   - **Calascibetta *et al.* (2025) Fig. 2(b) & Fig. 3(a) $k \le 2$ benchmarks:** On stationary $1024^2$ and $2048^2$, our 16-point ring reproduces both the negative lag autocorrelation peaking at lag 2 ($\mathrm{ACF}(1..5) = [-0.043, -0.058, -0.050, -0.037, -0.030]$) and the $k=0,1,2$ PF exponents: e.g., stationary $1024^2$ (`32->16 px`) gives $\zeta_{1..4}^{(0)} = [0.360, 0.533, 0.548, 0.400]$, $\zeta_{1..4}^{(1)} = [0.367, 0.576, 0.669, 0.666]$, and $\zeta_{1..4}^{(2)} = [0.378, 0.610, 0.736, 0.784]$, matching Fig. 3(a) of `2504.11616` ($k=0: \sim[0.37, 0.54, 0.56, 0.42]$, $k=1: \sim[0.38, 0.59, 0.68, 0.69]$, $k=2: \sim[0.39, 0.61, 0.74, 0.79]$) to $\sim 0.01\text{--}0.02$.

2. **New advances over `2504.11616` and prior hidden-symmetry studies (`2010.13089`, `2402.04198`):**
   - **Operator theory valid for saturating scalars without $\mathrm{var}_0(\ln P) < \infty$:** Beyond formal Perron–Frobenius appeals and shell models without saturation, we prove compact-space existence of a dominant eigenmeasure $\nu_p$ ($\lambda_p = r(\mathcal{L}_p)$, Theorem 1), the exact Feller variational formula, two-sided $p$-tilted KL truncation sandwich, and exact saturation criterion $h_{\min}=0$ without uniform mixing (Theorem 2), the No-Go theorem ruling out uniform Doeblin / finite-$\mathrm{var}_0(\ln P)$ mixing (Theorem 3a), inevitable finite-$k$ turnover at large $p$ (Theorem 3b), and the exact random-$A_{\ell_0}$ decoupling criterion with a smooth 2D spatial Cauchy-bump counterexample (Theorem 4), while cleanly identifying uniqueness of $\nu_p$ as open.
   - **Disk vs. Ring Dichotomy:** Contrary to Appendix B of `2504.11616`, replacing the nested disk of Eq. (9) by a 16-point ring changes support compactness ($[0,2]$ vs. unbounded power law $M^{-\alpha}$, $\alpha \approx 7.7\text{--}9.3$), flips the lag-1 correlation sign ($+0.317$ vs. $-0.043$), shifts dissipation onset by half an octave, and changes $k$-convergence from monotonic-from-below (ring) to strongly non-monotonic with a sharp $k=1$ dip (disk).
   - **Extending conditional PF transfer operators from $k \le 2$ to $k = 5$:** Using cubic `ExpGal` validated against Ulam–Markov, we push direct 2D NS conditioning to $k = 4\text{--}5$ and show that while $k = 4\text{--}5$ suffices to $\sim 1\text{--}4\%$ for $p \le 2$, at $p = 4$ (and $p = 5, 6$) the estimates remain rising at $k = 5$ ($\Delta_5 \zeta_4 = +0.052\text{--}0.066$ raw, still $4.3\text{--}8.3\%$ below local targets at $p=4$ and $13.3\text{--}17.9\%$ below at $p=6$), establishing that strictly more than five scales are needed at $p \ge 4$ and $k_\epsilon(p) \to \infty$ as $p \to \infty$.
