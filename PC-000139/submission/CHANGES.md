# Revision Notes (`CHANGES.md`) — Issue #11511 (PC-000139 / PC-139)

## Reviewer Request Addressed

### Reviewer Request 1 (Issue `#11511`, `2026-12-28T21:51:19Z`)
> 1. Please either prove Theorems 1 to 3 (including the stiff-first minimizer) for the actual tensor mode equation with time-dependent w(N), or restate the title, claim and exclusions as results for your local constant-w approximation I_C[w] rather than bounds holding for every causal history, because the factor C(w) is derived only for constant w. Solving the mode equation for w alternating between 1 (3 e-folds) and -0.3 (3 e-folds) gives a bulk-mode spectrum about 0.56 times the I_C value, and with 3 and 0.7 e-folds it falls about 2% below g(1) times the drop in e^X over one period, although the full integral including modes near k_end stayed above your bound in our limited tests.

---

## How Request 1 Was Addressed (Summary of Theoretical, Numerical, and Textual Changes)

We performed a comprehensive analytical and numerical investigation of the **actual linear tensor mode equation** $h_{k,NN} + \frac{3}{2}(1-w(N))h_{k,N} + (k/aH)^2 h_k = 0$ (using both a piecewise `DOP853` ODE solver and an independent closed-form $2\times 2$ Bessel transfer matrix, plus smooth de Sitter and numerical Starobinsky Bunch-Davies QFT simulations). Our analysis **confirms and analytically explains the reviewer's numerical observations**, proves that Theorems 1–3 **cannot** be extended verbatim as universal local-in-$N$ bounds for arbitrary time-dependent $w(N) \in (-1/3, 1]$ in the linear tensor mode equation, and accordingly **restates the title, claim, Theorems 1–3, and constraints precisely as results for the local constant-$w$ Bessel transfer functional $\mathcal{I}_C[w]$ (and unit-transfer WKB functional $I[w]$)**—supplemented by a complete linear mode-equation analysis, full-integral stress tests, and explicit prefactor-sensitivity ($\eta$) bounds.

### 1. Restatement of Title, Claim, Theorems, and Constraints (`SOLUTION.md`)
- **Title:** Changed from *"Universal Variational Reheating Bounds..."* to *"Variational Reheating Bounds for the Local Constant-$w$ PGW Transfer Functional, Linear Tensor Mode-Equation Analysis, and 2025–2026 Multi-Probe Constraints for PC-000139"*.
- **Claim, Result, Derivation, and Constraints:**
  - Theorems 1, 2, 3, Corollary 1.1, and all derived CMB / expanded Simons Observatory constraints are now stated explicitly as analytic results for the **local constant-$w$ PGW transfer functional $\mathcal{I}_C[w]$** (and unit-transfer WKB functional $I[w]$), never claiming them as proved bounds holding universally for the actual tensor mode equation across arbitrary causal $w(N)$.
  - In **Theorem 2**, we also sharpened the distinction between $I[w]$ and $\mathcal{I}_C[w]$: bang-bang stiff-first $\to$ soft-second is proved to be the **unique global minimizer** of $I[w]$, while for $\mathcal{I}_C[w]$ it asymptotically saturates Theorem 1's $\mathcal{I}_C[w]$ floor $g(w_{\max})(e^{X_0}-1)$ up to an $\mathcal{O}(1)$ additive constant (beating constant-$w$ by $g(\bar w_{\rm re})/g(w_{\max})$ and refuting Dorsch et al., arXiv:2606.28502), with the newly documented precision note that for $w_{\min} < 0$ at finite $X_0$, strict convexity of $f(w) = \mathcal{C}(w)\frac{1+3w}{2}$ near $w \le 0$ permits a subleading $\mathcal{O}(e^{-(1-3w_{\min})N_2})$ corner-smoothing reduction around $N_s$ (e.g., $-0.004873$ out of $3.424358$ at $N_{\rm re}=2.0, w_{\min}=-0.30, X_0=1.075$, still strictly above the Theorem 1 floor $2.457343$).
  - Added an explicit prefactor $\eta \equiv \mathcal{I}_{\rm mode}/\mathcal{I}_C^{\rm floor}$ into Theorem 3 ($\Delta N_*^{\max} = -\frac{1}{4}\ln\eta$) and reported tension sensitivity across $\eta \in \{0.50, 0.880, 1.000, 4.000\}$.
- **Comparison with known results & Sources:**
  - Corrected the earlier erroneous statement that 0 prior Physics Commons submissions existed on PC-139: explicitly documented accepted submission **Issue `#11138`** (`2026-12-27`–`2026-12-28`, `xiaohuang-6`, `partial result`, which restricted cold-plateau inference to fixed $\bar w_{\rm re} = 0$) as well as `#11511`, and added directly opened primary references `arXiv:1803.01038` (Saikawa & Shirai 2018) and `arXiv:1905.11960` (Figueroa & Tanin 2019).

---

### 2. Linear Mode-Equation Reproduction & Analytic Explanation of Reviewer's Findings (`SOLUTION.md` §6, `verify.py` Block 2)

1. **Non-Local Energy Identity & Radiation-Era Conservation (`verify.py` Block 2A):**
   - Derived the exact identity for $E_k(N) \equiv e^{X(N)}[(h_{k,N}+h_k)^2 + (k/aH)^2 h_k^2]$:
     $$\frac{dE_k}{dN} = \big(1 - 3w(N)\big)\,e^{X(N)}\,h_k(N)\,\big(h_{k,N}(N) + h_k(N)\big),$$
     which proves identical conservation $E_k(N) \equiv E_k(N_{\rm re})$ during subsequent radiation domination ($w = 1/3$). Verified numerically via piecewise `DOP853` ODE integration to $< 10^{-9}$ and against an independent closed-form $2\times 2$ Bessel transfer matrix to $< 10^{-7}$.

2. **Direct Reproduction of Both Reviewer Alternating Histories ($w \in \{1, -0.3\}$, `verify.py` Block 2B):**

   | Alternating Cycle $(N_1, N_2)$ | Transition Width $\delta$ ($\tanh$) | Mode Eq. / $\mathcal{I}_C$ | Mode Eq. / $[g(1)\Delta(e^X)]$ | $\mathcal{I}_C$ / $[g(1)\Delta(e^X)]$ |
   | :--- | :---: | :---: | :---: | :---: |
   | $(3.0, 3.0)$ | $0.00$ (sharp step) | **0.51663** | 1.98838 | 3.84873 |
   | $(3.0, 3.0)$ | $0.15$ (smooth) | **0.56515** | 2.41679 | 4.27635 |
   | $(3.0, 0.7)$ | $0.00$ (sharp step) | 0.80308 | **0.80867** ($-19.1\%$) | 1.00696 |
   | $(3.0, 0.7)$ | $0.15$ (smooth) | 0.85267 | **0.92231** ($-7.8\%$) | 1.08167 |
   | $(3.0, 0.7)$ | $0.22$ (smooth) | 0.87542 | **0.97461** ($-2.5\%$) | 1.11330 |

   *Result:* Smooth transitions ($\delta \approx 0.15$–$0.22$) reproduce both reviewer benchmarks directly ($\sim 0.565\times \mathcal{I}_C$ for $(3,3)$ and $\sim 2.5\%$ below $g(1)\Delta(e^X)$ for $(3,0.7)$), while sharp steps give an even larger bulk-period deficit ($0.5166\times \mathcal{I}_C$ and $19.1\%$ below $g(1)\Delta(e^X)$).

3. **Analytic Proof of Unbounded Bulk Breakdown ($\to 0$ as $N_2 \to \infty$, `verify.py` Block 2C):**
   - During a near-accelerating soft epoch $w_2 \to -1/3^+$ of duration $N_2$, $\kappa_k \approx x \equiv k/k_{\rm peak}$ is nearly frozen while modes obey $h_{NN} + 2h_N + x^2 h = 0$, experiencing overdamped **pre-horizon decay** $|h|^2 \sim \exp[-2N_2(1 - \sqrt{1-x^2})]$ before horizon re-entry at the subsequent $w_1 = 1$ peak. Integrating over one period with fixed net drop $\Delta X = 2(N_1 - N_2) = 3.0$ gives
     $$\frac{\mathcal{I}_{\rm mode}^{\rm period}}{g(1)\Delta(e^X)} \;\simeq\; \frac{1}{1-e^{-3}}\int_0^1 \exp\!\Big[-2N_2\big(1-\sqrt{1-x^2}\big)\Big]\,dx \;\sim\; \frac{1}{2(1-e^{-3})}\sqrt{\frac{\pi}{N_2}} \;\longrightarrow\; 0.$$
   - Closed-form Bessel matching confirms this law to $\sim 1\%$ across $N_2 \in \{0.7, 2, 5, 10, 20\}$:

   | $N_2$ ($w_2 = -1/3^+$) | $N_1$ ($w_1 = 1$) | Mode Eq. / $[g(1)\Delta(e^X)]$ | Analytic Integral | Asymptotic $\frac{1}{2(1-e^{-3})}\sqrt{\pi/N_2}$ |
   | :---: | :---: | :---: | :---: | :---: |
   | $0.7$ | $2.20$ | **0.82288** | 0.81372 | 1.11474 |
   | $2.0$ | $3.50$ | **0.59803** | 0.59239 | 0.65949 |
   | $5.0$ | $6.50$ | **0.39688** | 0.40092 | 0.41710 |
   | $10.0$ | $11.50$ | **0.28633** | 0.28931 | 0.29493 |
   | $20.0$ | $21.50$ | **0.20535** | 0.20658 | 0.20855 |

   *Consequence:* Proves rigorously that **no** universal local/interior-period lower bound $\int_{k(N_b)}^{k(N_a)}\Omega_{\rm GW}^{\rm mode}\,d\ln k \ge c\,(e^{X(N_a)} - e^{X(N_b)})$ with constant $c > 0$ holds for the actual tensor mode equation across arbitrary causal $w(N) \in (-1/3, 1]$.

4. **Full-Integral $[k_{\rm re}, k_{\rm end}]$ Analysis, UV Boundary Dependence, KKT / 2D-Dip Tests, & Starobinsky BD QFT (`verify.py` Blocks 2D–2F):**
   - **UV boundary dependence even at constant $w \equiv 1$ ($N_{\rm re}=4, X_0=8$):** Classical superhorizon IC ($h(0)=1, h_N(0)=0$) gives **$1.14775\times$** $g(1)(e^{X_0}-1)$, whereas sharp de Sitter Bunch-Davies QFT truncated at $k \le k_{\rm end}$ gives **$0.88007\times$** (**12.0% below** the floor even at constant $w=1$!). Smooth de Sitter exit ($\Delta N_t = 0.05$–$0.60$) integrated over all $k$ gives **$3.271$–$3.451\times$** (`0.939`–`1.952x` for $k \le k_{\rm end}$).
   - **Full-integral comparison at $X_0 = 8.0, N_{\rm re} = 10, \bar w_{\rm re} = 0.60$:**

   | History | Classical / Floor | Sharp dS BD ($k \le k_{\rm end}$) / Floor | $\mathcal{I}_C$ / Floor | Classical / $\mathcal{I}_C$ |
   | :--- | :---: | :---: | :---: | :---: |
   | Pure kination $w=1$ ($N_{\rm re}=4$) | 1.14775 | 0.88007 | 1.00000 | 1.14775 |
   | Stiff $\to$ matter $(6.0, 4.0)$ | 1.14819 | 0.88052 | 1.00040 | 1.14773 |
   | Stiff $\to (-0.3)$ $(6.923, 3.077)$ | 1.14812 | 0.88044 | 1.00033 | 1.14773 |
   | Alternating $(1,1.0),(-0.3,0.7)\to\text{rem}$ | 1.44128 | 1.16922 | 1.37683 | 1.04681 |
   | Alternating $(1,0.5),(-0.3,0.5)\to\text{rem}$ | 1.61777 | 1.25954 | 1.58388 | 1.02139 |
   | Constant $w = 0.60$ | 1.83498 | 1.51067 | 1.59274 | 1.15209 |
   | Radiation $\to$ stiff $(6.0, 4.0)$ | 6.05395 | 5.66097 | 5.71397 | 1.05950 |
   | Matter $\to$ stiff $(4.0, 6.0)$ | 57.17727 | 56.40812 | 66.45958 | 0.86033 |

   - **Analytic explanation & stress tests of why the full integral stayed above the floor:** Because generating pre-horizon damping $D(N_2)$ requires a preceding $w_2 \to -1/3^+$ epoch that boosts $e^X$ by $e^{+2N_2}$, and $e^{+2N_2}D(N_2) = \int_0^1 e^{+2N_2\sqrt{1-x^2}}\,dx > 1$ for all $N_2 > 0$, the exponential boost dominates when measured from $N = 0$. Confirmed by 40-bin KKT functional-derivative checks at $X_0 = 8.0$ (passing across classical and sharp dS BD for $w_{\min} \in \{0, -0.30\}$, while also detecting the small-$X_0$ corner-smoothing effect at $N_{\rm re}=2.0, X_0=1.08, w_{\min}=-0.30$), 30-point 2D dip searches (0/30 beat stiff-first), and numerical Starobinsky Bunch-Davies QFT simulations on alternating histories (`(1,3.0)/(-0.3,0.7)x2`: $\text{BD}_{\rm all}/\text{Floor} = 3.99$, $\text{BD}_{k\le k_{\rm end}}/\text{Floor} = 2.46$; `(1,0.5)/(-0.3,0.2)x10`: $5.52$ and $3.82$).
   - **Improved accuracy of 7-history $k \le 0.5 k_{\rm end}$ table (`verify.py` Block 2E):** Replaced the approximate $h_N^2 + \kappa^2 h^2$ estimator (and unsplit `solve_ivp` across discontinuities) with closed-form piecewise-constant Bessel transfer matrices and the radiation-era conserved mode energy $(h_N + h)^2 + \kappa^2 h^2$, shifting pure-stiff $k \le 0.5 k_{\rm end}$ from $2024.89$ to $1991.64$ (`Mode Eq./I_C = 1.0502`) and confirming constant-$w$ remains $2.13\times$ above stiff$\to$matter ($4249.03$ vs $1995.14$).
   - **Prefactor sensitivity (`verify.py` Block 6):** Verified that even a hypothetical $2\times$ mode-equation suppression ($\eta = 0.50$, $\Delta N_*^{\max} = +0.1733$) shifts Starobinsky and $\alpha$-T tensions by $\le 0.04\sigma$ (`2.07 -> 2.05 sigma`, `2.17 -> 2.15 sigma` vs `P-ACT-LB2-BK18`; `2.78 -> 2.75 sigma`, `2.92 -> 2.88 sigma` vs `SO(opt.)D`).

### 3. Additional Code Improvements in `verify.py`
- Upgraded `C_w(w)` from `gamma(p + 0.5)` to overflow-safe `gammaln(p + 0.5)` so `C_w(w)` evaluates cleanly with zero warnings arbitrarily close to $w = -1/3^+$ (e.g., $\mathcal{C}(-0.30) = 9.303\times 10^{-6}$, $\mathcal{C}(-0.33) = 9.887\times 10^{-54}$).
- Extended Block 1 random Monte Carlo verification from 2,000 histories on $[0, 1]$ to **4,000 histories** (2,000 on $[0, 1]$ plus 2,000 on $[-0.30, 1]$) and added an explicit assertion verifying the corner-smoothing nuance in $\mathcal{I}_C[w]$ at $N_{\rm re}=2.0, w_{\min}=-0.30$.
- Verified `python3 -B -W error verify.py` runs in **84.4 s** (well under 5 minutes), with **zero warnings**, **zero network calls**, stdlib/`numpy`/`scipy` only, and **exit code 0**.
