# Summary of Revision Round 2 Addressing Issue #11643

This document details how each of the three Round-2 reviewer requests on Physics Commons Issue `#11643` (`PC-1164` / `PC-001164`, comment `pc-intake:revision-2`, 2026-12-29) has been addressed in the revised `SOLUTION.md` and `verify.py`, and provides verbatim, copy-paste-ready replacement text to synchronize the GitHub issue body and `PC-001164/README.md` with the revised write-up.

---

## Request 1 — Restricting Theorem 6(i) and correcting every claim that a negative impulse-response excursion alone separates depleting-resource MILRO from pure branching

**Reviewer critique:** Pure continuous-time $n = 5$ Kinouchi–Copelli (KC) networks without any slow resource variable also produce negative impulse-response excursions because the refractory pool $R$ is itself a negative feedback: $\min G_{AA} \approx -0.031$ at $m = 0.92, h_0 = 0.02$; $-0.051$ at $m = 0.98, h_0 = 0.05$; and $-2.5 \times 10^{-5}$ at the Table B point $m = 0.72, h_0 = 1.52 \times 10^{-3}$.

**What we changed:**
1. **Withdrew unqualified strict-positivity claims everywhere** (`## Result`, `## Derivation` Section 6, the three-way separation table, `## Verification`, and `## Comparison with known results`): we no longer state that all pure-network impulse responses stay strictly positive or that a raw negative excursion alone separates MILRO from pure $n \ge 3$ refractory KC.
2. **Proved the exact unified $2 \times 2$ Positivity–Negativity Dichotomy Lemma (Section 6a of `SOLUTION.md`):**
   - For any stable $2 \times 2$ negative-feedback Jacobian $J = \begin{pmatrix} -a & -b \\ d & -e \end{pmatrix}$ ($bd > 0, e > 0$), $G_{11}(t) = (e^{Jt})_{11} > 0$ for all $t \ge 0$ **if and only if** $e - a \ge 2\sqrt{bd}$.
   - Derived exact closed-form first-zero and global-minimum formulas in all negative regimes: underdamped $G_{11}(t_{\min}) = -\sqrt{\frac{bd}{ae + bd}}\,e^{-\mu t_{\min}}$, critically damped $-\frac{a - e}{a + e}e^{-\frac{a+e}{2}t_{\min}}$, and overdamped $-\frac{\lambda_2 - e}{\lambda_1}e^{-\lambda_2 t_{\min}}$.
3. **Applied directly to pure continuous-time KC ($n \le 2$ vs. $n \ge 3, k = 1$ exponential refractory) and reproduced all three reviewer points to $< 10^{-12}$ in `verify.py`:**
   - Pure $n \in \{1, 2\}$ KC (and discrete linear branching in Theorem 5) have no separate refractory pool, so $G_{AA}(t) = e^{-at/\tau_a} > 0$ strictly for all $t \ge 0$.
   - Pure $n \ge 3, k = 1$ KC has $J_{\text{pure}} = \frac{1}{\tau_a}\begin{pmatrix} -a_r & -p_0 \\ 1 & -e_r \end{pmatrix}$ ($e_r = \frac{1}{n-2} = \frac{\tau_a}{\tau_R}$, $a_r = 1 + p_0 - m(1 - n F_0)$, $p_0 = \frac{F_0}{1 - (n-1)F_0}$), so $G_{AA}^{\text{pure}}(t) > 0\ \forall t \ge 0 \iff e_r - a_r \ge 2\sqrt{p_0}$.
   - Exact $n = 5$ strict-positivity thresholds: $m = 0.72 \implies F_0 \le 0.00063$ ($h_0 \le 1.79 \times 10^{-4}$); $m = 0.85 \implies F_0 \le 0.00573$ ($1.01 \times 10^{-3}$); $m = 0.92 \implies F_0 \le 0.00956$ ($1.19 \times 10^{-3}$); $m = 0.98 \implies F_0 \le 0.01311$ ($1.08 \times 10^{-3}$); $m = 1.00 \implies F_0 \le 0.01432$ ($9.87 \times 10^{-4}$). Thus pure $n = 5$ KC stays strictly positive across all Table B points with $m \in [0.85, 0.995]$ ($F_0 = 0.005$) and all $m \in [0.72, 1.00]$ at $h_0 = 10^{-4}$.
   - **Exact reproduction of all three reviewer counterexamples** (all underdamped, verified against `expm` to $< 10^{-12}$):
     - $m = 0.92, h_0 = 0.02$: $t_0 = 5.776\,\tau_a$, $t_{\min} = 8.200\,\tau_a$, $\min G_{AA} = \mathbf{-3.06839 \times 10^{-2}}$ ($G_{AA}(30) = +2.41 \times 10^{-6}$, $G_{AA}(45) = +5.23 \times 10^{-8}$).
     - $m = 0.98, h_0 = 0.05$: $t_0 = 3.790\,\tau_a$, $t_{\min} = 5.738\,\tau_a$, $\min G_{AA} = \mathbf{-5.10725 \times 10^{-2}}$ ($G_{AA}(30) = -1.26 \times 10^{-6}$, $G_{AA}(45) = -2.54 \times 10^{-9}$).
     - $m = 0.72, h_0 = 1.52 \times 10^{-3}$: $t_0 = 25.500\,\tau_a$, $t_{\min} = 28.593\,\tau_a$, $\min G_{AA} = \mathbf{-2.45230 \times 10^{-5}}$ ($-2.40820 \times 10^{-5}$ at exact $F_0 = 0.005$; $G_{AA}(45) = -6.04 \times 10^{-7}$).
4. **Proved a parameter-free universal post-refractory ceiling for $k = 1$ exponential refractory recovery AND mapped the exact Erlang $k \ge 2$ scope boundary separating slow depleting-resource MILRO ($\tau_x \gg \tau_R$) from pure refractory KC (Section 6b):**
   - From $h_0 > 0$ and $\ln(1 + u) < u$, $m(1 - n F_0) < 1 \implies a_r > p_0 > 0$ universally, yielding the exact bound for $k = 1$:
     $$\max\!\big(0, -G_{AA}^{\text{pure}}(t)\big) < \left(1 + \frac{t}{\tau_a}\right) e^{-\frac{t}{2\tau_R}} \qquad \forall m \ge 0,\ \forall h_0 > 0,\ \forall n \ge 3,\ \forall t \ge 0$$
     (and tighter $e^{-2} e^{-t/\tau_R}$ in overdamped/critical negative regimes), asserted across 756 $(n, m, h_0)$ points up to $n = 50, m = 2.5$ for $k = 1$ (max ratio $0.0561 < 1$).
   - **Exact Erlang $k \ge 2$ scope (Laplace transform $\widehat{G}_{AA}^{(k)}(s) = [s + a_r + \frac{p_0}{s}(1 - (\frac{k/\tau_R}{s+k/\tau_R})^k)]^{-1}$):** On our tested low-$n$ physiological grid ($n \in \{3, 5, 10\}, k \in \{2, 3, 5\}$), the $k = 1$ ceiling holds numerically (max ratios $0.0592, 0.0652, 0.0719$; oscillatory $\text{Re}(\lambda)\tau_R \le -0.744, -0.784, -0.607 < -0.5$; cortical $n = 5$ satisfies $\text{Re}(\lambda)\tau_R \le -0.7877$ up to $k = 50$). **Outside that low-$n$ domain, Erlang $k \ge 2$ breaks the $k = 1$ ceiling** as the refractory delay sharpens ($\text{CV}^2 = 1/k \to 0$): $k = 2, 3$ at $n = 50, m = 1.2$ ($\text{Re}(\lambda)\tau_R = -0.4637, -0.3192$), $k = 5$ at $n = 20, m = 1.5$ ($-0.3215$, **$713.0\times$** ceiling at $t \le 80\,\tau_R$), **Hopf bifurcation** at $k = 10, n = 50, m = 1.2$ ($+0.0743 > 0$), and sharp-delay $k = 50, n = 50, m = 1.0, h_0 = 1$ ($-0.3622$).
   - Because $\alpha$ and $(1 - n F_0)$ cancel identically in the normalized response $G_{AA}(t) = \delta\bar{\tilde{A}}(t)/\delta\bar{\tilde{A}}(0^+)$, slow MILRO ($\tau_x \in [50, 1000]\text{ ms}$) strictly violates the $k = 1$ / low-$n$ ceiling at its slow trough $t_{\min} \in [39.5, 107.0]\text{ ms}$ by **$3.7\times, 16.3\times, 107.1\times, 1{,}837.3\times, 23{,}514.0\times$** in the $3 \times 3$ MILRO Jacobian, and by **$12.8\times$ (full $N = 20{,}000$) / $13.6\times$ (subsampled $5\%$)** over $[45, 100]\text{ ms}$ in direct finite-$N$ asynchronous stochastic simulations (`S4`, vs. window-averaged ceiling $3.1368 \times 10^{-3}$).

---

## Request 2 — Withdrawing universal monotonicity / unique-crossing claims for $m^*(h_0, T)$ and universal monotonicity of pure-network $\Delta(T)$

**Reviewer critique:** Continuous-time $m^*(h_0, T)$ does not decrease monotonically for all $T > 0$ with a unique crossing ($h_0 = 10^{-3}, n = 2$ gives $m^* = 0.99988, 1.0014, 1.0032, 1.0019$ at $T/\tau_a = 0.1, 0.5, 2, 5$, crossing $1$ below $0.5$ and again near $14$; $n = 5$ rises from $1.0737$ to $1.0770$ between $T/\tau_a = 1$ and $3$), and pure-network $\Delta(T)$ does not always increase with $T$ ($n = 20, m = 1.2, h_0 = 10^{-4}$ falls from $23.59$ to $23.46\text{ dB}$ between $T/\tau_a = 30$ and $50$).

**What we changed:**
1. **Withdrew all universal claims** that $m^*(h_0, T)$ decreases monotonically for all $T > 0$, has a unique crossing of $m = 1$, or that pure-network continuous-time $\Delta(T)$ increases monotonically for all $(n, m, h_0, T > 0)$ across every section of `SOLUTION.md` and `verify.py`.
2. **Proved the exact small-$T$ asymptotic theorem ($T/\tau_a \to 0^+$, Section 4b of `SOLUTION.md`):**
   - Derived $\Delta(m; h_0, T) = \Delta_0 + \frac{10}{\ln 10}\kappa\,\frac{T}{3\tau_a}\Gamma(m, h_0) + O(T^2/\tau_a^2)$ with $\Delta_0 = 13.39538\text{ dB}$, $\kappa = 0.55826$, $\Gamma(m, h_0) = (1 - p_0) + m(1 - n F_0)$, and exact closed-form slope
     $$\left.\frac{\partial \Gamma}{\partial m}\right|_{m=1} = \frac{(1 - n F_0)\big[(n - 2) - (n - 1)^2 F_0\big]}{\big(1 - (n - 1)F_0\big)\big((2n - 1) - n(n - 1)F_0\big)}$$
     (verified to $< 10^{-7}$ across $n \in \{1, 2, 3, 5, 10, 20\}$).
   - For $n = 2$, $(n - 2) = 0 \implies \partial_m \Gamma|_{m=1} = -\frac{F_0(1 - 2F_0)}{(1 - F_0)(3 - 2F_0)} < 0$ **strictly for every $h_0 > 0$**, proving analytically that both endpoints $m^*(h_0, 0^+) < 1$ ($0.999337$ at $h_0 = 10^{-3}$) and $m^*(h_0, \infty) < 1$ are strictly subcritical. Hence across low/physiological drive $0 < h_0 < h_{0,\text{crit}}^{(n=2)} = 0.03200$, $m^*(h_0, T)$ is necessarily **non-monotonic with two crossings of $m = 1$**, whereas for $h_0 > 0.03200$ (e.g., $h_0 = 0.05$: $m^* = 0.97149, 0.99330, 0.98217$ at $T/\tau_a = 0.1, 2, 50$), the two crossings annihilate at $T/\tau_a = 2.181$ and $m^*(h_0, T) < 1$ remains strictly subcritical for all $T > 0$ (zero crossings).
3. **Reproduced and asserted all three reviewer counterexamples verbatim in `verify.py`:**
   - **CT $n = 2, h_0 = 10^{-3}$:** $T/\tau_a = 0.1 \implies \mathbf{0.99988}$, $0.5 \implies \mathbf{1.00142}$, $2 \implies \mathbf{1.00316}$, $5 \implies \mathbf{1.00190}$, $10 \implies 1.00050$, $14 \implies 1.00002$, $15 \implies 0.99994$; **two crossings**: upward at $T_{\text{cross},1} = \mathbf{0.12502\,\tau_a}$ ($< 0.5$) and downward at $T_{\text{cross},2} = \mathbf{14.2644\,\tau_a}$. Also reported both crossings for $h_0 = 1.019 \times 10^{-3}$ ($0.12636\,\tau_a = 0.505\text{ ms}$ up; $14.220\,\tau_a = 56.88\text{ ms}$ down) and $h_0 = 6.219 \times 10^{-3}$ ($0.37326\,\tau_a = 1.493\text{ ms}$ up; $8.884\,\tau_a = 35.54\text{ ms}$ down).
   - **CT $n = 5, h_0 = 10^{-3}$:** $m^*(0^+) = 1.074584$; $T/\tau_a = 0.1 \implies 1.07443$, $1 \implies \mathbf{1.07366}$, $2.5 \implies 1.07702$, $3 \implies \mathbf{1.07701}$, $5 \implies 1.06343$ (short-$T$ rise between $T/\tau_a = 1$ and $3$ on the refractory timescale $\tau_R = 3\,\tau_a$). Monotonic decline of $m^*(h_0, T)$ is explicitly restricted to the **tested post-refractory ranges** ($T/\tau_a \in [5, 100]$ for $n = 2$; $T/\tau_a \in [5, 300]$ for $n = 5$, downward crossing $108.95\text{–}111.91\text{ ms}$).
   - **Pure-network $\Delta(T)$ at $n = 20, m = 1.2, h_0 = 10^{-4}$ ($\tau_R = 18\,\tau_a$):** $T/\tau_a = 10 \implies 21.3049$, $20 \implies 23.4670$, $25 \implies 23.6201$, $30 \implies \mathbf{23.5896}$, $40 \implies 23.4787$, $50 \implies \mathbf{23.4601}$, $100 \implies 23.4905$, $200 \implies 23.4920$, $2000 \implies 23.4853\text{ dB}$ (drop $30 \to 50$: **$-0.1295\text{ dB}$**), explained directly by the same negative-feedback mechanism when $\tau_R = (n - 2)\tau_a \gg \tau_a$ and $m > 1$. Pure-network $\Delta(T)$ monotonicity is explicitly restricted to the **tested low-$n$, subcritical/near-critical range** ($n = 5, m \in \{0.72, 0.92, 0.98\}, h_0 = 10^{-4}, T \in [5, 2000]\text{ ms}$).

---

## Request 3 — Updating the comparison text (and all stale fields) in Issue #11643 and `PC-001164/README.md`

**Audit of exact stale text currently on GitHub Issue `#11643` and `TianyuCodings/physics-commons-solutions/main/PC-001164/README.md`:**
Round-1 automation updated only `### Result` (truncated at 3,500 chars) and `### Materials` in Issue `#11643`, leaving three issue body sections and `README.md` stale from Round 0:
1. **Issue `#11643` -> `### Earlier submissions this builds on`** (2,506 chars, truncated mid-macro): still contains Round-0 `Comparison with known results`, including:
   - `"bounding reverberating-to-critical V1 gains to \le 0.52\text{ dB}"` (presenting $m \approx 0.98$ as awake V1), and
   - `"proving that transient critical slowing down pulls the mean-rate optimum in the *opposite* direction (supercritical $m^* > 1$) at short windows $T < T_{\text{cross}}$ before crossing to subcritical $m^* < 1$ at $T > T_{\text{cross}}$ ($T_{\text{cross}} = 71.4\text{ ms}$ for $\Del"` (presenting the withdrawn discrete-time crossover as a proven result).
2. **Issue `#11643` -> `### Which open part does this address?`** (1,500 chars, truncated at `decrea`): still contains Round-0 text (`Shew et al. 2015 ex vivo turtle visual cortex` and Round-0 framing).
3. **Issue `#11643` -> `### Result`** (3,500 chars, truncated mid-word at `smooth finite-f`): contains Round-1 Items 1–2 only and misses Theorems 3–6 and Round-2 corrections.
4. **Issue `#11643` -> `### Sources used`** (3,111 chars, truncated at item 12): still carries the Round-0 23-item bibliography rather than the updated 28-item bibliography (missing Lien & Scanziani 2013, Reinhold et al. 2015, Murray et al. 2014, Clawson et al. 2017, Siegle et al. 2021, Rudelt et al. 2023).
5. **`TianyuCodings/physics-commons-solutions/main/PC-001164/README.md`** (and pinned commit `76f033ba...`): still 100% Round-0 text (`T_cross = 71.4 ms` and `101.7 ms`, brief-flash `1.01298`, `m = 0.98` as awake V1, unique MILRO zero crossing in all damping regimes, runtime `47.05 s`). **Action required:** regenerate `PC-001164/README.md` directly from the revised `submission/PC-001164/SOLUTION.md` (with heading `# PC-1164: Does proximity to criticality increase the dynamic range of awake visual cortex?` and footer `## Reproduce` / `## Provenance`).

### Copy-Paste-Ready Replacement Blocks for Issue `#11643` Body

#### A. Replacement for `### Which open part does this address?` (1,474 chars — verbatim match to `SOLUTION.md`, fits under 1,500-char cap without truncation)

```markdown
Physics Commons **PC-001164** (posed by Kinouchi & Copelli 2006 building on Beggs & Plenz 2003; prior dynamic-range tests limited to *in vitro*, anesthetized, or *ex vivo* preparations: Shew et al. 2009; Gautam et al. 2015; Clawson et al. 2017) asks whether shifting **awake mammalian visual cortex** toward a continuous activity-propagation transition increases fixed-interval response dynamic range $\Delta$, using perturbation-response or finite-size tests controlling for arousal, subsampling, and common input (Tian et al. 2022, `arXiv:2306.05635`; Sipling, Zhang & Di Ventra 2026, `arXiv:2604.21071`).

Because we cannot perform new *in vivo* awake V1 experiments, both the empirical dynamic-range change and the intrinsic branching parameter $m$ of awake V1 (spanning $\approx 72\%$ recurrence / $\tau \approx 10\text{–}12\text{ ms}$ in awake mouse V1 L4 [Reinhold et al. 2015; Wilting & Priesemann 2019] to longer autocorrelation scales) remain open. This submission resolves the **theoretical and experimental-identifiability part** within canonical models: (1) analytical laws for baseline-matched ($F_0$), fixed-drive ($h_0$), arousal-covarying, and finite-window ($T$) protocols across $m \in [0.72, 0.995]$; (2) subsampling-invariant separation of intrinsic propagation from slow common input via perturbation plus annihilation filtering; and (3) exact positivity bounds and post-refractory separation of depleting-resource MILRO from pure refractory branching.
```

#### B. Replacement for `### Earlier submissions this builds on` (2,489 chars — verbatim match to `## Comparison with known results` in `SOLUTION.md`, fits under 2,500-char cap without truncation)

```markdown
- **Prior Physics Commons tracker:** `OpenRSI-Foundation/physics-commons` lists Challenge `#546` (closed, partly upheld; posing source Kinouchi & Copelli 2006) and submission `#11643`; no competing solution exists. Round 2 removes all withdrawn discrete crossover claims and syncs the issue body with `SOLUTION.md`.
- **Beyond Kinouchi & Copelli (2006), Larremore et al. (2011), Williams-García et al. (2014), Zierenberg et al. (2020), Fosque et al. (2021):** Theorems 1–3 extend zero-drive theory to $h_0 > 0$ and baseline-matched vs. arousal protocols across $m \in [0.72, 0.995]$, proving fixed-$F_0$ continuation to $m_{\max}(F_0) > 1$ ($+1.79\text{–}4.21\text{ dB}$ from $0.72\text{–}0.92$ vs. $\le 0.52\text{ dB}$ from $0.98$), collapse $\Phi(u)$ with subcritical $m^*(h_0) = 1 - C_n\sqrt{h_0} < 1$, and arousal reversal ($\delta r_{0,\text{crit}} = 21.80$ vs. $1.57\text{ Hz}$).
- **Beyond Azizpour et al. (2026, `10.1038/s42005-026-02584-w`):** Complementing variability-aware theory, Theorem 4 treats fixed-window mean-rate $\Delta(T)$ in continuous-time asynchronous KC (withdrawing discrete modulo-$n$ artifacts): small-$T$ asymptotics prove $m^*(h_0, T)$ is non-monotonic (crossing $m = 1$ twice for $n = 2$ below $h_0 \approx 0.0320$, e.g. $0.505, 56.88\text{ ms}$ at $h_0 = 1.019 \times 10^{-3}, \tau_a = 4\text{ ms}$, vs. $0$ crossings above; rising on $T/\tau_a \in [1, 3]$ for $n = 5$ before declining on tested $T/\tau_a \ge 5$, crossing at $108.95\text{–}111.91\text{ ms}$); $20/100\text{ ms}$ flashes stay subcritical ($0.99984$).
- **Beyond Touboul & Destexhe (2017), Wilting & Priesemann (2018, 2019), de Heuvel et al. (2020), Tian et al. (2022), Rudelt et al. (2023):** Theorem 5 derives $r_k = b_1 m^k + b_2\lambda_c^k$ under AR(1) common input ($\alpha$-invariant $b_2/b_1$) and pairs perturbations with $D_k = r_{k+1} - m r_k$ to recover $(m, \lambda_c, f_{\text{ext}})$.
- **Beyond Sipling, Zhang & Di Ventra (2025, 2026, `arXiv:2604.21071`), Gautam et al. (2015):** Theorem 6 proves positivity $e_r - a_r \ge 2\sqrt{p_0}$ for pure KC ($n \ge 3, k = 1$), documents dips outside it, proves the universal $k = 1$ ceiling $\max(0, -G_{AA}^{\text{pure}}(t)) < (1 + t/\tau_a)e^{-t/(2\tau_R)}$ violated by slow MILRO ($3.7\times\text{–}23{,}514\times$ over $\tau_x \in [50, 1000]\text{ ms}$) noting high-$n$/supercritical Erlang $k \ge 2$ breakdown, and restricts pure-KC $\Delta(T)$ monotonicity to tested low-$n$ regimes ($-0.13\text{ dB}$ dip at $n = 20, m = 1.2$).
```

#### C. Replacement for `### Result` (Compact Issue-Body Summary, 3,487 chars — covers all 6 revised theorems under the 3,500-char cap without truncation; full version is in `submission/SOLUTION.md`)

```markdown
Across canonical excitable, branching, and slow-resource models evaluated as **model illustrations over assumed parameters** spanning awake mouse V1 L4 recurrence ($m \approx 0.72$ at $\Delta t = 4\text{ ms}$ / $0.92$ at $1\text{ ms}$, $\tau \approx 10\text{–}12\text{ ms}$; Lien & Scanziani 2013; Reinhold et al. 2015; Wilting & Priesemann 2019) to anesthetized cat V1 ($m \approx 0.98$ at $4\text{ ms}$ / $0.995$ at $1\text{ ms}$), shifting $m \to 1$ depends on protocol and operating point via six theorems (full write-up in `submission/SOLUTION.md`, verified in `verify.py`, 114.95 s):

1. **Baseline-matched control (Theorem 1):** For $h(F; m) = g(F) - mF$, fixed $F_0 > 0$ gives $R(m \mid F_0) = 9(\bar{g}'_{0.9} - m)/(\bar{g}'_{0.1} - m)$, strictly increasing past $m = 1$ to $m_{\max}(F_0) = g(F_0)/F_0 > 1$ (gain at $r_0 = 5\text{ Hz}$: $+4.208\text{ dB}$ from $0.72 \to 1$, $+1.788\text{ dB}$ from $0.92 \to 1$ vs. $+0.519\text{ dB}$ from $0.98 \to 1$, $+0.138\text{ dB}$ from $0.995 \to 1$).
2. **Fixed tonic drive (Theorem 2):** Drive $h_0 > 0$ yields $\Delta(m; h_0) = \Delta_c(0) - \sqrt{2g''(0)h_0}\Phi(u) + O(h_0)$ and a trichotomy: refractory KC ($n \ge 2$) peaks subcritical ($1 - m^* = C_n\sqrt{h_0} + O(h_0) > 0$), exponential ($n = 1$) gives $m^* \equiv 1$, hyperbolic gives $m^* = 1 + h_0/F_{\max} > 1$.
3. **Arousal sign reversal (Theorem 3):** Co-elevating $F_0$ reverses $d\Delta/dm$ when $dF_0/dm > -\partial_m\Delta|_{F_0}/\partial_{F_0}\Delta|_m$ ($\delta r_{0,\text{crit}} = 21.80\text{ Hz}$ from $m = 0.72$ vs. $1.57\text{ Hz}$ from $0.98$ at $r_0 = 5\text{ Hz}$).
4. **Fixed window $[0, T]$ (Theorem 4):** Discrete modulo-$n$ crossovers ($71.4, 101.7\text{ ms}$) and brief-flash shift ($1.01298$) are withdrawn. In continuous-time asynchronous KC, small-$T$ asymptotics prove $m^*(h_0, T)$ is **non-monotonic**: for $n = 2$, $m^*(0^+) < 1$ for all $h_0 > 0$, yielding **two crossings** below $h_0 \approx 0.0320$ (at $10^{-3}$: $m^* = 0.99988, 1.00142, 1.00316, 1.00190$ at $T/\tau_a = 0.1, 0.5, 2, 5$, crossings $0.125, 14.26\,\tau_a$; at $1.019 \times 10^{-3}, \tau_a = 4\text{ ms}$: $0.505, 56.88\text{ ms}$) vs. $0$ above; for $n = 5$, $m^*$ rises $1.07366 \to 1.07701$ on $T/\tau_a \in [1, 3]$ before declining on tested $T/\tau_a \ge 5$ (crossing $108.95\text{–}111.91\text{ ms}$). Brief $20/100\text{ ms}$ flashes stay subcritical ($0.99984$).
5. **Subsampled common input (Theorem 5):** Under AR(1) common input, $r_k = b_1 m^k + b_2\lambda_c^k$ has $\alpha$-invariant $b_2/b_1$; impulse perturbation + $D_k = r_{k+1} - m r_k$ recovers $(m, \lambda_c, f_{\text{ext}})$ subsampling-invariantly.
6. **Pure refractory vs. slow MILRO (Theorem 6):** Pure $n \ge 3, k = 1$ KC is strictly positive iff $e_r - a_r \ge 2\sqrt{p_0}$, going negative outside ($\min G_{AA} = -0.0307$ at $m=0.92, h_0=0.02$; $-0.0511$ at $0.98, 0.05$; $-2.45 \times 10^{-5}$ at $0.72, 1.52 \times 10^{-3}$), so sign alone does not separate MILRO from pure KC. Every pure $k = 1$ KC obeys $\max(0, -G_{AA}^{\text{pure}}(t)) < (1 + t/\tau_a)e^{-t/(2\tau_R)}$ (verified on tested low-$n$ Erlang $k \le 5$; fails for high-$n$/supercritical or sharp-delay $k \ge 2$, e.g. $k=5, n=20, m=1.5$), violated by slow MILRO ($3.7\times\text{–}23{,}514\times$ over $\tau_x \in [50, 1000]\text{ ms}$; $12.8\times\text{–}13.6\times$ in finite-$N$ `S4`). Pure-KC $\Delta(T)$ monotonicity is restricted to tested low-$n$ regimes ($n = 5, m \le 0.98$; $-0.130\text{ dB}$ dip at $n = 20, m = 1.2$).
```

#### D. Replacement for `### Sources used` (compact complete 28-source block, `< 2,100` chars; replaces truncated Round-0 23-item list)
Replace the stale Round-0 23-item list in Issue `#11643` with the updated 28-item bibliography in `## Sources` of `submission/PC-001164/SOLUTION.md` (adding Lien & Scanziani 2013, Murray et al. 2014, Reinhold et al. 2015, Clawson et al. 2017, Siegle et al. 2021, and Rudelt et al. 2023, and removing the misattributed Shew et al. 2015 entry), or use the compact truncation-safe block below:

```markdown
All 28 sources below were opened directly (full bibliographic entries in `submission/SOLUTION.md`):
1. Beggs & Plenz (2003): `doi:10.1523/JNEUROSCI.23-35-11167.2003` (`PMC6741045`)
2. Kinouchi & Copelli (2006): `arXiv:q-bio/0601037`; `doi:10.1038/nphys289`
3. Shew et al. (2009): `doi:10.1523/JNEUROSCI.3864-09.2009`
4. Niell & Stryker (2010): `doi:10.1016/j.neuron.2010.01.033`
5. Larremore, Shew & Restrepo (2011): `arXiv:1008.0022`; `doi:10.1103/PhysRevLett.106.058101`
6. Lien & Scanziani (2013): `doi:10.1038/nn.3488`
7. Williams-García et al. (2014): `arXiv:1405.6232`; `doi:10.1103/PhysRevE.90.062714`
8. Murray et al. (2014): `doi:10.1038/nn.3862`
9. Gautam et al. (2015): `doi:10.1371/journal.pcbi.1004576`
10. Reinhold, Lien & Scanziani (2015): `doi:10.1038/nn.4153`
11. Clawson et al. (2017): `doi:10.1371/journal.pcbi.1005574`
12. Touboul & Destexhe (2017): `arXiv:1503.08033`; `doi:10.1103/PhysRevE.95.012413`
13. Wilting & Priesemann (2018): `arXiv:1608.07035`; `doi:10.1038/s41467-018-04725-4`
14. Zierenberg, Wilting & Priesemann (2018): `arXiv:1807.01479`; `doi:10.1103/PhysRevX.8.031018`
15. Wilting & Priesemann (2019): `arXiv:1804.07864`; `doi:10.1093/cercor/bhz049`
16. Ma et al. (2019): `doi:10.1016/j.neuron.2019.08.031`
17. Stringer et al. (2019): `doi:10.1126/science.aav7893`
18. Zierenberg et al. (2020): `arXiv:1905.10401`; `doi:10.1103/PhysRevResearch.2.013115`
19. de Heuvel et al. (2020): `arXiv:2005.00608`; `doi:10.1103/PhysRevE.102.040301`
20. Fosque et al. (2021): `arXiv:2010.02938`; `doi:10.1103/PhysRevLett.126.098101`
21. Siegle et al. (2021): `https://pubmed.ncbi.nlm.nih.gov/33473216/`
22. Spitzner et al. (2021): `arXiv:2007.03367`; `doi:10.1371/journal.pone.0249447`
23. Tian et al. (2022): `arXiv:2306.05635`; `doi:10.1162/netn_a_00269`
24. Rudelt et al. (2023): `arXiv:2305.13427`
25. Sipling et al. (2025): `arXiv:2405.06834`; `doi:10.1103/vwk9-79f7`
26. Azizpour et al. (2026): `arXiv:2602.09491`; `doi:10.1038/s42005-026-02584-w`
27. Sipling, Zhang & Di Ventra (2026): `arXiv:2604.21071`
28. Munn et al. (2026): `doi:10.1103/xby9-6mtn`
```
