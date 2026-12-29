# Revision Summary for Physics Commons PC-001864 (Issue #11681)

This revision addresses all three numbered reviewer requests on issue `#11681` (`pc-intake:revision-1`) and fixes four additional secondary inaccuracies uncovered during a complete end-to-end audit of `SOLUTION.md`, `verify.py`, and the cited literature.

---

## Response to Reviewer Request 1 (Small-Strain Pseudogap Exponent $\theta$)

**Reviewer request:**
> Please correct the claim that the small-strain exponent is about 0.18–0.27 (close to 1/4), including the statement about the true exponent in annealed 2D and 3D glasses: your `verify.py` output also gives $\theta = 0.05 \pm 0.04$ (2D $T_p = 0.12$, bilateral), $0.34 \pm 0.07$ ($T_p = 0.08$, cutoff $0.035$), about $1.0\text{–}1.4$ ($T_p = 0.06$, $+$ shear), $4.6 \pm 1.3$ ($T_p = 0.05$) and $0.03 \pm 0.07$ (3D $T_p = 0.20$), and your $T_p = 0.08$ two-population fit disfavours $q_1 = 5/4$ against a free $q_1 = 0.98$ ($2\Delta\mathrm{LL} = 10.3$), so please report these and either limit the claim to where it holds or state that $\theta$ is not determined by these data.

**What changed:**
- **Withdrawn claim:** Removed every claim (in `## Result`, `## Which open part`, `## Derivation`, and `## Comparison with known results`) that the small-strain tail exponent is $\hat{\theta} \approx 0.18\text{–}0.27$ / close to $1/4$ or that the true exponent in annealed 2D and 3D glasses is consistent with $\theta = 1/4$.
- **Revised conclusion:** Explicitly state that **the asymptotic small-strain pseudogap exponent $\theta$ is NOT determined by these finite-size data** (also noted explicitly in `## Claim`). Theoretical values $\theta = 1/4$ ($\eta = 0$) and $\theta = 2/3$ ($\eta = 1$) in Proposition 1 are now presented strictly as theoretical benchmarks rather than values confirmed by the dataset.
- **Complete unfiltered reporting (new Tables C and D in `SOLUTION.md`, Tables 3 and 5 in `verify.py`):**
  - **2D $T_p = 0.12$ ($\gamma_{\mathrm{cut}} = 0.025$):** unilateral $\hat{\theta}^+ = 0.210 \pm 0.058$, bilateral $\hat{\theta}^\pm = 0.052 \pm 0.039$ (and two-population bilateral $q_1 = 1.012 \pm 0.046$, disfavoring $q_1 = 5/4$ by $2\Delta\mathrm{LL} = 28.13$).
  - **2D $T_p = 0.08$ (cutoff scan & two-population fit):** single-Weibull $\hat{\theta}^+$ rises monotonically with cutoff from $0.011 \pm 0.096$ ($\gamma_{\mathrm{cut}} = 0.015$) to $0.183 \pm 0.080$ ($0.025$) and $0.342 \pm 0.070$ ($0.035$) [bilateral: $0.035 \pm 0.071 \to 0.131 \pm 0.058 \to 0.286 \pm 0.052$]; full two-population fit yields free $q_1^+ = 0.982 \pm 0.079$ ($\hat{\theta} = -0.018 \pm 0.079$) and $q_1^\pm = 1.033 \pm 0.061$, disfavoring $q_1 = 5/4$ with $2\Delta\mathrm{LL} = 10.29$ ($+$) and $11.82$ ($\pm$) (and disfavoring $q_1 = 5/3$ with $2\Delta\mathrm{LL} = 58.58$ and $90.21$).
  - **2D $T_p = 0.06$:** unilateral $\hat{\theta}^+ = 0.996 \pm 0.413$ ($\gamma_{\mathrm{cut}} = 0.035$) and $1.422 \pm 0.349$ ($\gamma_{\mathrm{cut}} = 0.045$); bilateral $\hat{\theta}^\pm = 0.457 \pm 0.208$ and $0.779 \pm 0.190$; two-population free $q_1^+ = 1.262 \pm 0.396$, $q_1^\pm = 1.048 \pm 0.199$.
  - **2D $T_p = 0.05$ ($\gamma_{\mathrm{cut}} = 0.055$):** $\hat{\theta}^+ = 4.585 \pm 1.348$, $\hat{\theta}^\pm = 4.516 \pm 0.842$ (bulk-cliff dominated).
  - **3D $T_p = 0.50, 0.20, 0.08$:** $T_p = 0.50$ gives $0.119 \pm 0.073$ ($+$) / $0.167 \pm 0.059$ ($\pm$); $T_p = 0.20$ gives $0.029 \pm 0.067$ ($+$) / $0.100 \pm 0.055$ ($\pm$); $T_p = 0.08$ gives $0.325 \pm 0.132$ / $0.261 \pm 0.096$ ($\gamma_{\mathrm{cut}} = 0.015$) and $0.225 \pm 0.095$ / $0.265 \pm 0.075$ ($\gamma_{\mathrm{cut}} = 0.025$).
  - **Per-$N$ pooling-bias diagnostic:** Added at 2D $T_p = 1.00$ ($\gamma_{\mathrm{cut}} = 0.015$), showing individual-$N$ fits yield $\hat{\theta}^+ \in [0.167, 0.198]$ on 5 of 6 sizes vs. pooled $0.252 \pm 0.023$, demonstrating upward pooling bias whenever $h_N$ drifts downward with $N$.
  - **Gap-bound clarity:** Reported both the deterministic model-free upper bound $g_0 < g_{\min} = \min(\gamma_1)$ and the Weibull profile-likelihood $g_{0,95}$ together with all $2\Delta\mathrm{LL}$ values (now including 3D, where $2\Delta\mathrm{LL} = 4.02$ unilaterally vs. $2.54$ bilaterally at 3D $T_p = 0.08, \gamma_{\mathrm{cut}} = 0.025$, and $5.38$ at 2D $T_p = 1.00$ bilateral).

---

## Response to Reviewer Request 2 ($N$-Homogeneity Collapse of $h_N(\gamma; T_p)$)

**Reviewer request:**
> Please correct the statement that $h_N$ collapses cleanly for all annealed $T_p \le 0.20$ with $p$ between $0.13$ and $0.995$: at 2D $T_p = 0.12$ your own test rejects $N$-independence for $+$ shear at $\gamma = 0.030, 0.040$ and $0.055$ ($p = 0.048, 0.024, 0.019$; these rows are not in Table B), the headline $T_p = 0.05$ entry has $p = 0.084$, and some bilateral tests also give small $p$ ($0.019$ at 2D $T_p = 0.20$, $0.003$ at 3D $T_p = 0.20$), so please list these cases and qualify the claim accordingly.

**What changed:**
- **Withdrawn claim:** Removed the sweeping statements that $h_N$ collapses cleanly for all annealed $T_p \le 0.20$ with $p \in [0.13, 0.995]$ and that finite-$L$ drift vanishes for all $T_p \le 0.20$.
- **Complete 42-row Table B (zero omitted rows):** Expanded Table B in `SOLUTION.md` (and Table 2 in `verify.py`) from the previous 18 selected rows to **all 42 tested $(\text{dim}, T_p, \gamma_0)$ rows** (30 in 2D, 12 in 3D), with both unilateral $+$ and bilateral $\pm$ LRT $p$-values and bold highlighting of every entry with $p < 0.10$.
- **Explicit listing and qualification of every failing/marginal case:**
  - **2D $T_p = 0.12 \approx T_{\mathrm{MCT}}$:** now explicitly includes $\gamma_0 = 0.002, 0.010, 0.030, 0.040, 0.055$, showing the unilateral rejections at $\gamma_0 = 0.030, 0.040, 0.055$ ($p^+ = 0.048, 0.024, 0.019$; bilateral $p^\pm = 0.907, 0.187, 0.448$; and $p^\pm = 0.064$ at $\gamma_0 = 0.002$). Per-$N$ diagnostic shows these rejections come from $h_{128}^+$ being *lower* than $N \ge 256$ ($p^+(N \ge 256) = 0.970$ at $\gamma_0 = 0.040$ and $0.790$ at $0.055$; $p^-(N \ge 128) = 0.977$ and $0.647$).
  - **2D $T_p = 0.05$:** explicitly qualifies the headline $\gamma_0 = 0.040$ entry as marginal ($p_{\chi^2}^+ = 0.084$, verified by $B=10{,}000$ parametric bootstrap $p = 0.081$, based on $4$ total unilateral events: $1/180, 3/160, 0/100$; bilateral $p^\pm = 0.178$ on $11$ events; $\gamma_0 = 0.055$ has $p^+ = 0.311, p^\pm = 0.352$).
  - **2D $T_p = 0.20$:** explicitly lists $\gamma_0 = 0.004$ bilateral rejection ($p^\pm = 0.019$; unilateral $p^+ = 0.588$; non-monotonic $h_N^\pm/2 = 6.73, 6.11, 4.27, 5.30 \times 10^{-4}$).
  - **3D $T_p = 0.20$:** explicitly lists $\gamma_0 = 0.002$ ($p^+ = 0.043, p^\pm = 0.036$) and $\gamma_0 = 0.015$ ($p^+ = 0.091, p^\pm = 0.003$, monotonic drop $47.0 \to 31.4 \to 27.1\times 10^{-4}$), and notes that in 3D ($\rho=1.0$, $T_{\mathrm{MCT}} = 0.104$) $T_p = 0.20 \approx 1.9\,T_{\mathrm{MCT}}$ is still a high-temperature liquid quench with $e_{\mathrm{IS}}$ drifting ($0.2500 \to 0.2454$).
  - **2D $T_p = 1.00$:** explicitly lists all 4 rows in Table B ($p^+ \in [0.001, 0.018]$, $p^\pm \in [0.005, 0.037]$ for $N \le 2048$).
- **Narrowed collapse & extrapolation claim:** Strict $N$-homogeneity across all tested strains (both $+$ and $\pm$ shear) is claimed **only** where it passes: deeply annealed/ultrastable glasses strictly below $T_{\mathrm{MCT}}$—**2D $T_p = 0.08$** ($p^+ \in [0.286, 0.989]$, $p^\pm \in [0.554, 0.924]$), **2D $T_p = 0.06$** ($p^+ \in [0.127, 0.995]$, $p^\pm \in [0.327, 0.977]$), and **3D $T_p = 0.08$** ($p^+ \in [0.225, 0.434]$, $p^\pm \in [0.120, 0.508]$)—with 2D $T_p = 0.05$ qualified as sparse/marginal. Macroscopic survival bounds $S_N(\gamma_0) \le \exp[-N h_{\mathrm{lo},95}(\gamma_0)]$ are explicitly labeled as **conditional** on $N$-extensivity persisting beyond the simulated sizes and inapplicable where $h_N$ drifts downward with $N$.

---

## Response to Reviewer Request 3 (Proposition 2 Item 2 & Proposition 3 $N^*$ Scaling)

**Reviewer request:**
> Please fix two formulas: Proposition 2, item 2, is false for negative eigenvalues (for $H = -(I - J/4)$, with $J$ the all-ones $4\times 4$ matrix and a patch of 2 sites, the left side is $-1$ and the claimed bound is $-2$; the factor $1/(1 - |S|/N)$ is valid only for a non-negative right side), and $N^* \propto \exp(E_{\mathrm{def}}/T_p)$ does not follow from your Proposition 3, which gives $N^* = c_1^{-q_2/(q_2 - 1 - \theta)} c_2^{(1+\theta)/(q_2 - 1 - \theta)}$ with $q_2$ about $4\text{–}5$ and a fitted $c_2$ that changes several-fold between $T_p = 0.08$ and $0.06$.

**What changed:**
- **Proposition 2, item 2 (fixed and rigorously proved for all signs):**
  - *Before:* Claimed unconditionally $\lambda_{\min}^\perp(\mathcal{H}(\gamma)) \le \mathbf{u}_S^\top \mathcal{H}_{SS}\mathbf{u}_S / (1 - |S|/N)$ and $\lambda_{\min}^\perp(\mathcal{H}(\gamma)) \le \lambda_{\min}(\mathcal{H}_{SS}) / (1 - |S|/N)$ (false when the numerator is negative).
  - *After:* Proved the exact sign-safe bound separating non-negative and negative Rayleigh quotients using $1 - |S|/N \le \|\mathbf{w}\|^2 \le 1$:
    $$\lambda_{\min}^\perp(\mathcal{H}(\gamma)) \le \max\!\left(\lambda_{\min}(\mathcal{H}_{SS}(\gamma)),\; \frac{\lambda_{\min}(\mathcal{H}_{SS}(\gamma))}{1 - |S|/N}\right) = \begin{cases} \dfrac{\lambda_{\min}(\mathcal{H}_{SS}(\gamma))}{1 - |S|/N}, & \lambda_{\min}(\mathcal{H}_{SS}(\gamma)) \ge 0, \\[8pt] \lambda_{\min}(\mathcal{H}_{SS}(\gamma)), & \lambda_{\min}(\mathcal{H}_{SS}(\gamma)) < 0, \end{cases}$$
    (and the analogous statement for general unit $\mathbf{u}_S$, plus explicit domain restrictions $2 \le |S| \le N$ in item 1 and $1 \le |S| < N$ in item 2). The local-instability corollary ($\lambda_{\min}(\mathcal{H}_{SS}) \le 0 \implies \lambda_{\min}^\perp(\mathcal{H}) \le \lambda_{\min}(\mathcal{H}_{SS}) \le 0$) now follows directly from the non-positive branch.
  - *Verified in `verify.py` Suite 1 & Suite 3:* Explicitly tests the reviewer's counterexample $H = -(I_4 - J_4/4)$, $|S|=2, N=4$ ($\lambda_{\min}^\perp = -1 \le -1$, exact equality, vs. old erroneous $-2$), the sharp positive example $H = +(I_4 - J_4/4)$ ($\lambda_{\min}^\perp = +1 \le +1$), and $2{,}550$ random symmetric zero-translation matrices across $d \in \{1, 2, 3\}$ and positive/indefinite/negative spectra, and uses the sign-safe formula in Suite 3.
- **Proposition 3 $N^*(T_p)$ temperature-scaling formula (withdrawn and replaced):**
  - *Before:* Claimed $N^*(T_p)$ grows as $N^*(T_p) \propto \exp(+E_{\mathrm{def}}/T_p)$.
  - *After:* Withdrew $N^*(T_p) \propto \exp(+E_{\mathrm{def}}/T_p)$ everywhere and kept the exact Proposition 3 identity
    $$N^*(T_p) = c_1(T_p)^{-\frac{q_2}{q_2 - q_1}}\, c_2(T_p)^{\frac{q_1}{q_2 - q_1}} \qquad (q_1 = 1 + \theta).$$
    Explicitly documented both reasons why $\exp(+E_{\mathrm{def}}/T_p)$ fails: (i) the super-linear exponent $-q_2/(q_2 - q_1) \in [-1.46, -1.30]$ on $c_1$ (for $q_2 \approx 4.1\text{–}5.1$), and (ii) the multi-fold temperature dependence of $c_2(T_p)$ ($c_2(0.06)/c_2(0.08) = 7.33\times$ free, $5.20\times$ at $q_1 = 5/4$, with $q_2$ steepening from $4.13 \to 5.09$; and $0.71\text{–}0.75\times$ even at fixed $(q_1, q_2)$). Reported the exact ratios $N^*(0.06)/N^*(0.08) = 9.89\times$ (free) and $13.68\times$ ($q_1=5/4$) vs. naive $\exp[E_{\mathrm{def}}(\frac{1}{0.06}-\frac{1}{0.08})] = 5.01\times$, and verified Proposition 3 algebraically and numerically in `verify.py` Suites 1 and 4.

---

## Additional Proactive Fixes Identified During Audit

1. **Fixed 2D $T_p = 1.00, N = 4096$ bilateral bug in `verify.py`:** The archive entry `d2_T1.00_N4096` contains $+xy$ shear only (`fm = 0`, `gm = inf`). The previous `verify.py` inadvertently included $N=4096$ in bilateral $[\pm]$ tests at $T_p = 1.00$, creating spurious $p^\pm = 0.000$ ($G \le 113.4$) and distorting $h^\pm/2$ and $\hat{\theta}^\pm$. Bilateral tests at 2D $T_p = 1.00$ now restrict to $N \in \{128, 256, 512, 1024, 2048\}$ where both $\pm xy$ shears exist ($p^\pm \in [0.005, 0.037]$, $\hat{\theta}^\pm = 0.170\text{–}0.188$).
2. **Corrected Lerner et al. (2018) dimension:** Previous `SOLUTION.md` described Lerner, Procaccia, Rainone, and Singh (*Phys. Rev. E* 98, 063001, 2018, `arXiv:1806.09134`) as simulating 3D swap glasses; direct inspection of `Protocol7.tex` confirms they simulated **2D** swap glasses at $\rho = 1.1$ ($T_{\mathrm{MCT}} = 0.274$). Fixed in `## Comparison with known results`.
3. **Removed unarchived 3D hysteron/unloading percentages:** Previous `SOLUTION.md` quoted 3D unloading/hysteron percentages ($41.7\% \to 72.7\%$) that are not stored in the embedded archive and not verified by `verify.py`. These unverified numbers were removed so that every numerical claim in `SOLUTION.md` is reproduced directly by `verify.py`.
4. **Clarified archive provenance, dynamic ensemble count, & literature inspection:** Documented clearly which suites run live from scratch (Suites 1–3) vs. which audit the embedded 10,710-sample measurement archive (Suite 4), fixed the hard-coded `26 ensembles` label in `verify.py` to dynamically assert and report all `29` 2D ensembles (`26` with $N \ge 128$ plus `3` at $N=64$) and `9` 3D ensembles, updated `## Sources` to list only directly opened papers with verified arXiv IDs/DOIs/URLs, and verified that `verify.py` runs standalone from `/tmp` with Python 3 stdlib + `numpy` + `scipy` only in `69.01s` with exit code `0`.
