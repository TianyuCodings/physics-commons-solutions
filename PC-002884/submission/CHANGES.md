# Summary of Revisions for PC-002884 (Issue #12782)

This document lists every change made in `SOLUTION.md` and `verify.py` in direct response to Reviewer Requests 1, 2, and 3 on GitHub Issue #12782 (`pc-intake:revision-1`), together with exact old vs. new numbers verified by `python3 verify.py`.

---

## Request 1: Correct Two Self-Contradictory Statements

### Request 1(a): GP `mixed_model` `+2 sigma` bound at `1.75 n_0` and reclassification out of "zero pQCD"
- **Old statement (`previous/SOLUTION.md` lines 17, 136, 218):** Placed the `arXiv:2406.09273` GP `mixed_model` under the `(zero pQCD)` pure-lattice section and claimed `GP mixed model +2\sigma lower bound 0.3332–0.3356 > 1/3`, bolding `0.3354 (0.3332)` at `1.75 n_0` as exceeding `1/3`.
- **What our routines actually give & why the classification was wrong:**
  - At `1.75 n_0` (`SNM Taylor K_0 = 240 MeV, Q_0 = 0`), the GP `mixed_model` `+2 sigma` lower bound is **`0.33319`**, which is strictly **below `1/3 = 0.33333...`** (pointwise $z = +1.864 < 2$ at $\mu_I = 13.957\,\mathrm{GeV}$, simultaneous max-$T$ confidence $59.4\%$ across $j = 30\dots 49$). Only at `2.00 n_0` does it exceed `1/3` (**`0.33556 > 1/3`**, $z = +4.186$).
  - Furthermore, as verified directly in `arXiv:2406.09273` (`draft1.tex`), `mixed_model` explicitly combines **$\chi$PT + LQCD + NNLO pQCD**, and its maximum $+2\sigma$ bound is attained at $\mu_I = 13.96\,\mathrm{GeV}$ (far above the lattice upper endpoint $\mu_I = 3.14\,\mathrm{GeV}$, where the GP is dominated by NNLO pQCD).
- **New statement (`SOLUTION.md` Result §2, Derivation §4.I.3, Comparison; `verify.py` §3c):**
  - Reclassified GP `mixed_model` completely out of "zero pQCD" into its own explicitly labeled subsection (`Combined chiPT + LQCD + NNLO pQCD GP mixed_model; INCLUDES pQCD — NOT zero-pQCD`).
  - Reported all GP `mixed_model` values to 5 decimal places and explicitly stated that `1.75 n_0` gives **`0.33319 < 1/3`** (`BELOW 1/3`) while `2.00 n_0` gives **`0.33556 > 1/3`** (`EXCEEDS 1/3`).
  - Added explicit assertions in `verify.py` confirming `best_gp_2s < 1/3` (`0.33319`) at `1.75 n_0` and `best_gp_2s > 1/3` (`0.33556`) at `2.00 n_0`.

### Request 1(b): Exhaustive NLO 2SC gap minimax enumeration (reporting every hold and every fail)
- **Old statement (`previous/SOLUTION.md` lines 18, 42, 142, 217; `previous/verify.py` lines 911–925):** Made unqualified summary claims (`surviving minimization over all NLO 2SC pairing gaps`), suppressed printing `FLAG alpha_s = 0.2710, X = 2` in `verify.py`, and omitted $\mu_H = 4.0\,\mathrm{GeV}$ entirely.
- **What our routines actually give across the complete 24-case grid** ($\mu_H \in \{3.0, 4.0\}\,\mathrm{GeV}$, $\alpha_s(2\,\mathrm{GeV}) \in \{0.2710, 0.2994\}$, $X \in \{1, 2\}$, $\sigma \in \{-0.23, 0.00, +0.45\}$ at Drischler $\Lambda = 500, n_L = 0.21\,\mathrm{fm}^{-3} = 1.31\,n_0$):
  - **17 of 24 cases HOLD** ($\min_{\Delta \ge 0} c_{s,\min}^2 > 1/3$, conformal window closed).
  - **7 of 24 cases FAIL** ($\min_{\Delta \ge 0} c_{s,\min}^2 \le 1/3$, finite conformal 2SC window $[\Delta_B, \Delta_A]$ remains open):
    1. $\mu_H = 3.0\,\mathrm{GeV}, \alpha_s = 0.2710, X = 2, \sigma = +0.45$: exact minimax **`0.33269`** at $\Delta^* = 108.93\,\mathrm{MeV}$ (5 MeV grid: **`0.33287`** $\approx 0.3329$ at $110\,\mathrm{MeV}$); surviving window **$[104.76, 112.61]\,\mathrm{MeV}$**.
    2. $\mu_H = 4.0\,\mathrm{GeV}, \alpha_s = 0.2710, X = 1, \sigma = +0.45$: exact minimax **`0.33085`** ($\approx 0.3309$) at $\Delta^* = 167.12\,\mathrm{MeV}$ (5 MeV grid: `0.33108`); surviving window **$[143.25, 182.85]\,\mathrm{MeV}$**.
    3. $\mu_H = 4.0\,\mathrm{GeV}, \alpha_s = 0.2710, X = 2, \sigma = -0.23$: exact minimax **`0.33229`** at $\Delta^* = 95.90\,\mathrm{MeV}$; window **$[74.99, 101.89]\,\mathrm{MeV}$**.
    4. $\mu_H = 4.0\,\mathrm{GeV}, \alpha_s = 0.2710, X = 2, \sigma = +0.00$: exact minimax **`0.33186`** at $\Delta^* = 103.39\,\mathrm{MeV}$; window **$[74.99, 112.94]\,\mathrm{MeV}$**.
    5. $\mu_H = 4.0\,\mathrm{GeV}, \alpha_s = 0.2710, X = 2, \sigma = +0.45$: exact minimax **`0.33046`** at $\Delta^* = 125.03\,\mathrm{MeV}$; window **$[74.99, 151.92]\,\mathrm{MeV}$**.
    6. $\mu_H = 4.0\,\mathrm{GeV}, \alpha_s = 0.2994, X = 1, \sigma = +0.45$: exact minimax **`0.33196`** at $\Delta^* = 193.43\,\mathrm{MeV}$; window **$[183.20, 200.64]\,\mathrm{MeV}$**.
    7. $\mu_H = 4.0\,\mathrm{GeV}, \alpha_s = 0.2994, X = 2, \sigma = +0.45$: exact minimax **`0.33136`** at $\Delta^* = 148.11\,\mathrm{MeV}$; window **$[123.85, 163.78]\,\mathrm{MeV}$**.
- **New statement (`SOLUTION.md` Result §2, Which open part, Derivation §4.I.4, Comparison; `verify.py` §3e):** Removed every unqualified claim, tabulated all 24 cases (both 5 MeV grid and exact continuous `brentq` crossing $c_A(\Delta^*) = c_B(\Delta^*)$) along with every surviving conformal window, and added explicit assertions in `verify.py` checking `17 HOLD / 7 FAIL`, `0.33269` (grid `0.33287`), and `0.33085`.

---

## Request 2: Withdraw "Entire Upper Half of Allowed CFL Range (60–140 MeV)" Claim & Verify `arXiv:2504.03834`

- **Old statement (`previous/SOLUTION.md` line 219):** Claimed `"demonstrating that the entire upper half of the astrophysically allowed CFL range (60–140 MeV) forces sup cs^2 > 1/3"`, while omitting multiple rows of the 18-case CFL threshold grid (including `mu_H=2.6, X=2, sig=+0.45`, `mu_H=3.0, sig=0/+0.45`, `mu_H=4.0, sig=-0.23/+0.45`) and misstating the title of `arXiv:2504.03834`.
- **Direct verification of `arXiv:2504.03834` (`source.tex`):**
  - Exact published title: *Color superconductivity under neutron-star conditions at next-to-leading order* (Geißel, Gorda & Braun 2025).
  - Exact bound in abstract & main text: using a uniform prior $\Delta_{\rm CFL}^* \in [0, 1]\,\mathrm{GeV}$ and $\sigma \in [-0.5, 0.5]$ marginalized over NS astrophysical posteriors, `2504.03834` obtains a $95\%$ credible **upper limit** $\Delta_{\rm CFL}(\mu_B = 2.6\,\mathrm{GeV}) \lesssim 140\,\mathrm{MeV}$ for its "symmetric" ensemble ($n_L = n_{\rm TOV}, c_{s,\rm ext}^2 = 2/3$; weaker for the "conservative" ensemble).
  - `arXiv:2504.03834` establishes **NO lower bound of `60 MeV`** (prior starts at $0\,\mathrm{MeV}$; the CFL-over-NQM stability threshold Eq. (12) is negligible/negative at $\mu_B = 2.6\,\mathrm{GeV}$).
- **Old vs. new numbers & statements (`SOLUTION.md` Result §3, Derivation §4.II.1, Sources #15, Comparison; `verify.py` §4a):**
  - **Withdrawn completely:** the `"entire upper half (60–140 MeV)"` claim.
  - **Tabulated all 18 cases** of $\Delta_{\rm crit}^{(A,0)}$, $\Delta_{\rm crit}^{(A,\rm on)}$, $\Delta_{\rm crit}^{\rm loc}$, and ratio $\Delta_{\rm crit}^{(A,0)}/\Delta_{\rm crit}^{\rm loc}$ across $\mu_H \in \{2.6, 3.0, 4.0\}\,\mathrm{GeV}$, $X \in \{1, 2\}$, $\sigma \in \{-0.23, 0.00, +0.45\}$.
  - Explicitly stated and asserted in `verify.py` that at $\mu_H = 2.6\,\mathrm{GeV}$, $\Delta_{\rm crit}^{(A,0)}$ spans **$58.73\text{–}70.41\,\mathrm{MeV}$** ($\sigma = -0.23$), **$65.14\text{–}78.10\,\mathrm{MeV}$** ($\sigma = 0$), and **$87.87\text{–}105.35\,\mathrm{MeV}$** ($\sigma = +0.45$), so gaps below those thresholds (e.g., $0\text{–}78.1\,\mathrm{MeV}$ at $X=1, \sigma=0$ and $0\text{–}105.3\,\mathrm{MeV}$ at $X=1, \sigma=+0.45$) do **not** trigger the trace-anomaly violation, and only gaps in the parameter-dependent upper sub-interval $(\Delta_{\rm crit}^{(A,0)}, \sim 140\,\mathrm{MeV}]$ do.
  - Corrected the title of `arXiv:2504.03834` in `## Sources` (and corrected the quoted Komoltsev–Kurkela `2111.05350` range from `[0.299, 0.323]` to their exact published `[0.30, 0.32]` for $X \in [1, 4]$).

---

## Request 3: Conditional Framing, Removal of Both Prohibited Phrases, and Full Lattice Bootstrap / Look-Elsewhere Analysis

- **Removed phrases:**
  - Removed `"using no phenomenological equation-of-state (EOS) parametrizations"` completely from `SOLUTION.md`.
  - Removed `"zero look-elsewhere bias"` completely from `SOLUTION.md`.
- **Explicit conditional framing throughout `SOLUTION.md`:**
  - Clearly distinguished unconditional thermodynamic implications (Theorems 1 & 2) from all quantitative violation bounds, which are explicitly presented as **conditional on their stated low-density and high-density inputs**.
  - Explicitly labeled every $1.75\text{–}2.00\,n_0$ nuclear-matter anchor as a **phenomenological nuclear-matter EOS parametrization** (Hebeler et al. `1303.4662` Eq. (2) Skyrme-like SNM fit or $(K_0, Q_0)$ nuclear-matter Taylor expansion around $n_0$), distinguishing them from empirical saturation ($n_0$) and tabulated $\mathrm{N^3LO}$ $\chi$EFT ($n \le 1.31\,n_0$).
- **Full Lattice Bootstrap & Look-Elsewhere Effect (LEE) Analysis (`arXiv:2406.09273`, $300 \times 2000$ bootstraps):**
  - Explicitly acknowledged that $\mu_I = 3.130\,\mathrm{GeV}$ (grid index 298) was post-selected as the high-$\mu_I$ point with the lowest median $p_I/p_{\rm SB} = 0.90429$.
  - Evaluated and tabulated pre-specified a-priori fixed points ($\mu_I = 2.50, 3.00, 3.14\,\mathrm{GeV}$), post-selected $\mu_I = 3.13\,\mathrm{GeV}$, naive union across $[1.50, 3.14]\,\mathrm{GeV}$, plateau infimum across $[2.50, 3.14]\,\mathrm{GeV}$, and **distribution-free simultaneous marginal-rank LEE-corrected confidence bands** across both $[1.50, 3.14]\,\mathrm{GeV}$ (164 points, $q_{95}(R) = 0.975775$, $N_{\rm eff} = 2.06$) and $[0.70, 3.14]\,\mathrm{GeV}$ (244 points, $q_{95}(R) = 0.984750$, $N_{\rm eff} = 3.28$):

| Anchor | Old claim (`3.13 GeV`, "zero LEE") | New a-priori `3.14 GeV` ($P_{\rm pw}$, $5\%$ lower) | New post-sel `3.13 GeV` ($P_{\rm pw}$, $5\%$ lower) | Naive union $[1.50,3.14]$ $P_{\rm any}$ | LEE-corr. $[1.50,3.14]$ $P_{\rm sim}$ ($95\%$ lower) | LEE-corr. $[0.70,3.14]$ $P_{\rm sim}$ ($95\%$ lower) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| $1.00\,n_0$ (emp. sat.) | med `0.3077`, $P=4.5\%$ | `0.30772` ($4.6\%$, `0.28990`) | `0.30769` ($4.5\%$, `0.28994`) | $4.65\%$ | $0.7\%$ (`0.28602`) | $0.2\%$ (`0.28383`) |
| $1.31\,n_0$ (Drischler) | med `0.3230`, $P=24.3\%$ | `0.32295` ($24.3\%$, `0.30313`) | `0.32296` ($24.3\%$, `0.30320`) | $25.80\%$ | $11.7\%$ (`0.29905`) | $6.2\%$ (`0.29641`) |
| $1.75\,n_0$ (SNM Taylor) | med `0.3378`, $P=60.5\%$ | `0.33780` ($60.7\%$, `0.31555`) | `0.33784` ($60.5\%$, `0.31566`) | $64.00\%$ | **$45.5\%$** (`0.31138`) | **$34.5\%$** (`0.30825`) |
| $2.00\,n_0$ (SNM Taylor) | med `0.3432`, $P=72.8\%$ | `0.34314` ($72.7\%$, `0.31976`) | `0.34320` ($72.8\%$, `0.31989`) | $76.50\%$ | **$59.9\%$** (`0.31553`) | **$48.8\%$** (`0.31221`) |

  - Explicitly concluded that pure lattice + Cohen at $1.75\text{–}2.00\,n_0$ gives only a **modest-confidence ($60.5\%\text{–}72.8\%$ pointwise, $45.5\%\text{–}59.9\%$ LEE-corrected on $[1.50, 3.14]\,\mathrm{GeV}$) suggestive signal** conditional on phenomenological SNM parametrizations, with all $95\%$ lower bounds strictly below $1/3$—never a high-confidence proof.
